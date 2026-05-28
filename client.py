import socket
import json
import threading
import time
import struct
import queue
import hashlib
import time

class Client:
    def __init__(self, host='localhost', port=5904):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((host, port))
        self.username = None
        self.send_lock = threading.Lock()
        self.receive_lock = threading.Lock()
        self.running = True
        self.response_queue = queue.Queue()
        self.secret_key = "123"  # 固定密钥
        self.start_receive_messages()

    def generate_dynamic_key(self):
        current_time = int(time.time())
        # 向下取整到最近的10秒
        time1 = str(int(current_time / 10) * 10 - 10)
        time2 = str(int(current_time / 10) * 10 + 10)

        # 生成两个哈希值
        hash1 = hashlib.sha256((self.secret_key + time1).encode()).hexdigest()
        hash2 = hashlib.sha256((self.secret_key + time2).encode()).hexdigest()

        return hash1 + hash2

    def send_message_with_length(self, message_dict):
        print("client sending: ", message_dict)
        message_bytes = json.dumps(message_dict).encode()
        length_prefix = struct.pack('!I', len(message_bytes))
        self.socket.sendall(length_prefix + message_bytes)

    def receive_message(self):
        try:
            length_bytes = self.socket.recv(4)
            if not length_bytes:
                return None

            message_length = struct.unpack('!I', length_bytes)[0]
            message_bytes = b''
            remaining = message_length
            while remaining > 0:
                chunk = self.socket.recv(min(remaining, 4096))
                if not chunk:
                    return None
                message_bytes += chunk
                remaining -= len(chunk)

            message = json.loads(message_bytes.decode())
            print("Received raw message:", message)  # 调试输出
            return message

        except Exception as e:
            print(f"Error receiving message: {e}")
            return None

    def wait_for_response(self, timeout=5):
        try:
            return self.response_queue.get(timeout=timeout)
        except queue.Empty:
            return {
                'status': 'error',
                'message': 'Response timeout'
            }

    def register(self, username, password):
        dynamic_key = self.generate_dynamic_key()
        message = {
            'action': 'register',
            'information': {
                'username': username,
                'password': password,
                'dynamic_key': dynamic_key
            }
        }
        with self.send_lock:
            self.send_message_with_length(message)
        return self.wait_for_response()

    def login(self, username, password):
        dynamic_key = self.generate_dynamic_key()
        message = {
            'action': 'login',
            'information': {
                'username': username,
                'password': password,
                'dynamic_key': dynamic_key
            }
        }
        with self.send_lock:
            self.send_message_with_length(message)
        response = self.wait_for_response()
        if response and response.get('status') == 'success':
            self.username = username
        return response

    def create_chat(self, users):
        print(f"Client: Creating chat with users: {users}")
        message = {
            'action': 'create_chat',
            'information': {
                'users': users
            }
        }
        try:
            with self.send_lock:
                print("Client: Sending create_chat request...")
                self.send_message_with_length(message)

            response = self.wait_for_response()
            print(f"Client: Received response: {response}")
            return response

        except Exception as e:
            print(f"Client: Error in create_chat: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }

    def send_message(self, group_id, message_text):
        message = {
            'action': 'send_message',
            'information': {
                'sender': self.username,
                'group_id': group_id,
                'message': message_text
            }
        }
        with self.send_lock:
            self.send_message_with_length(message)
        return self.wait_for_response()

    def get_history(self, group_id):
        message = {
            'action': 'get_history',
            'information': {
                'username': self.username,
                'group_id': group_id
            }
        }
        with self.send_lock:
            self.send_message_with_length(message)
        return self.wait_for_response()

    def start_receive_messages(self):
        def receive_messages():
            while self.running:
                try:
                    with self.receive_lock:
                        message = self.receive_message()
                        if message:
                            if message.get('type') == 'new_message':
                                # 处理新消息通知
                                print(f"\nReceived new message: {message}")
                            else:
                                # 其他响应放入队列
                                print(f"Putting message in queue: {message}")  # 调试输出
                                self.response_queue.put(message)
                except Exception as e:
                    print(f"Error in receive_messages: {e}")
                    if not self.running:
                        break
                    time.sleep(0.1)  # 发生错误时短暂暂停

        receive_thread = threading.Thread(target=receive_messages)
        receive_thread.daemon = True
        receive_thread.start()

    def close(self):
        self.running = False
        if self.socket:
            self.socket.close()


# 使用示例
if __name__ == "__main__":
    # 创建客户端实例
    client = Client()

    try:
        # 注册示例
        response = client.register("testuser", "password123")
        print("Register response:", response)

        # 登录示例
        response = client.login("testuser", "password123")
        print("Login response:", response)

        # 创建聊天示例
        response = client.create_chat(["testuser", "user2"])
        print("Create chat response:", response)

        # 如果创建聊天成功，发送消息
        if response and response.get('status') == 'success':
            group_id = response.get('group_id')
            response = client.send_message(group_id, "Hello, this is a test message!")
            print("Send message response:", response)

            # 获取历史消息
            response = client.get_history(group_id)
            print("Get history response:", response)

        # 保持程序运行一段时间以接收消息
        time.sleep(10)

    finally:
        client.close()