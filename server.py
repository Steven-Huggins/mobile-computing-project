import socket
import threading
import json
import struct
import logging
from datetime import datetime
from message_handler import MessageHandler
from database import Database
import hashlib
import time

class Server:
    def __init__(self, host='localhost', port=5904):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        self.clients = {}  # {username: (socket, address, connect_time)}
        self.message_handler = MessageHandler()
        self.database = Database()
        self.ip_connections = {}  # {ip: connection_count}
        self.secret_key = "123"
        self.logged_in_users = {}  # {client_socket: username}
        logging.basicConfig(
            filename='server_connections.log',
            level=logging.INFO,
            format='%(asctime)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

    def verify_user_auth(self, client_socket, username):
        """验证用户是否已登录且用户名匹配"""
        if client_socket not in self.logged_in_users:
            return False
        return self.logged_in_users[client_socket] == username

    def verify_dynamic_key(self, received_key):
        current_time = int(time.time())
        time1 = str(int(current_time / 10) * 10 - 10)
        time2 = str(int(current_time / 10) * 10 + 10)

        # 分别计算两个时间点的哈希值
        hash1 = hashlib.sha256((self.secret_key + time1).encode()).hexdigest()
        hash2 = hashlib.sha256((self.secret_key + time2).encode()).hexdigest()

        # 从接收到的key中分离出两个哈希值
        if len(received_key) == 128:  # 确保收到的key长度正确 (两个sha256哈希值的长度)
            received_hash1 = received_key[:64]
            received_hash2 = received_key[64:]

            # 只要匹配其中一个时间点的哈希值即可
            if received_hash1 == hash1 or received_hash2 == hash2:
                return True

        return False

    def send_response(self, client_socket, response_dict):
        try:
            response_bytes = json.dumps(response_dict).encode()
            length_prefix = struct.pack('!I', len(response_bytes))
            client_socket.sendall(length_prefix + response_bytes)
            print(f"Response sent: {response_dict}")
        except Exception as e:
            print(f"Error sending response: {e}")

    def receive_message(self, client_socket):
        try:
            length_bytes = client_socket.recv(4)
            if not length_bytes:
                return None

            message_length = struct.unpack('!I', length_bytes)[0]

            message_bytes = b''
            remaining = message_length
            while remaining > 0:
                chunk = client_socket.recv(min(remaining, 4096))
                if not chunk:
                    return None
                message_bytes += chunk
                remaining -= len(chunk)

            message = json.loads(message_bytes.decode())
            return message

        except Exception as e:
            print(f"Error receiving message: {e}")
            return None

    def start(self):
        print(f"Server started on {self.host}:{self.port}")
        logging.info(f"Server started on {self.host}:{self.port}")
        while True:
            client_socket, address = self.server_socket.accept()
            ip = address[0]

            self.ip_connections[ip] = self.ip_connections.get(ip, 0) + 1

            connect_time = datetime.now()
            logging.info(
                f"New connection from {address} at {connect_time}. Total connections from this IP: {self.ip_connections[ip]}")
            print(f"New connection from {address}")

            threading.Thread(target=self.handle_client, args=(client_socket, address, connect_time)).start()

    def handle_client(self, client_socket, address, connect_time):
        client_info = None
        ip = address[0]

        while True:
            try:
                message = self.receive_message(client_socket)
                if not message:
                    break
                print("message get:", message)
                action = message.get('action')
                info = message.get('information')

                # 验证动态密钥
                if action in ['register', 'login']:
                    if not self.verify_dynamic_key(info.get('dynamic_key', '')):
                        response = {
                            'status': 'error',
                            'message': 'Invalid dynamic key'
                        }
                        self.send_response(client_socket, response)
                        continue

                if action == 'register':
                    response = self.database.register_user(info['username'], info['password'])
                    self.send_response(client_socket, response)

                elif action == 'login':
                    response = self.database.verify_user(info['username'], info['password'])
                    if response['status'] == 'success':
                        self.clients[info['username']] = (client_socket, address, connect_time)
                        self.logged_in_users[client_socket] = info['username']
                        client_info = info['username']
                        logging.info(f"User {info['username']} logged in from {address}")
                    self.send_response(client_socket, response)

                elif action == 'heartbeat':
                    response = {'status': 'success', 'message': 'heartbeat received'}
                    self.send_response(client_socket, response)

                # 检查客户端是否已登录
                elif client_socket not in self.logged_in_users:
                    response = {
                        'status': 'error',
                        'message': 'Not logged in'
                    }
                    self.send_response(client_socket, response)
                    continue

                # 如果信息中包含username，验证是否与登录用户匹配
                elif 'username' in info and info['username'] != self.logged_in_users[client_socket]:
                    response = {
                        'status': 'error',
                        'message': 'Username mismatch'
                    }
                    self.send_response(client_socket, response)
                    continue

                # 处理其他操作
                elif action == 'create_chat':
                    try:
                        print(f"Server: Creating chat with users: {info['users']}")
                        response = self.message_handler.create_chat(info['users'])
                        print(f"Server: Create chat response: {response}")

                        if response:
                            self.send_response(client_socket, response)
                        else:
                            error_response = {
                                'status': 'error',
                                'message': 'Failed to create chat'
                            }
                            self.send_response(client_socket, error_response)

                    except Exception as e:
                        print(f"Server: Error in create_chat handler: {e}")
                        error_response = {
                            'status': 'error',
                            'message': str(e)
                        }
                        self.send_response(client_socket, error_response)

                elif action == 'send_message':
                    connection_count = self.ip_connections.get(ip, 0)
                    response = self.message_handler.handle_message(
                        info['sender'],
                        info['group_id'],
                        info['message'],
                        ip,
                        connection_count
                    )

                    group_users = self.database.get_group_users(info['group_id'])
                    for user in group_users:
                        if user in self.clients:
                            try:
                                self.send_response(self.clients[user][0], response)
                            except Exception as e:
                                print(f"Error sending to user {user}: {e}")
                                del self.clients[user]
                                if self.clients[user][0] in self.logged_in_users:
                                    del self.logged_in_users[self.clients[user][0]]

                elif action == 'get_history':
                    response = self.message_handler.get_chat_history(
                        info['username'],
                        info['group_id']
                    )
                    self.send_response(client_socket, response)

            except Exception as e:
                print(f"Error handling client: {e}")
                break

        # 清理断开的客户端连接
        if client_socket in self.logged_in_users:
            del self.logged_in_users[client_socket]

        if client_info:
            if client_info in self.clients:
                del self.clients[client_info]
                disconnect_time = datetime.now()
                session_duration = disconnect_time - connect_time
                logging.info(f"User {client_info} disconnected from {address}. Session duration: {session_duration}")
                print(f"Client {client_info} disconnected")
        else:
            logging.info(f"Unknown client disconnected from {address}")

        # 更新IP连接计数
        self.ip_connections[ip] = max(0, self.ip_connections[ip] - 1)
        client_socket.close()


if __name__ == "__main__":
    server = Server()
    server.start()