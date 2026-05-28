from database import Database
import time
import json
import os


class MessageHandler:
    def __init__(self):
        self.database = Database()
        self.group_id_file = "current_group_id.txt"
        self.load_current_group_id()

    def load_current_group_id(self):
        try:
            with open(self.group_id_file, 'r') as f:
                self.current_group_id = int(f.read().strip() or '0')
        except FileNotFoundError:
            self.current_group_id = 0
            self.save_current_group_id()

    def save_current_group_id(self):
        with open(self.group_id_file, 'w') as f:
            f.write(str(self.current_group_id))

    def handle_connection(self, ip, username=None):
        """处理新的连接并返回连接统计信息"""
        try:
            # 记录连接
            connection_data = self.database.log_connection(ip, username)

            # 获取该IP的统计信息
            total_connections = self.database.get_ip_stats(ip)
            connection_history = self.database.get_ip_history(ip)

            return {
                'status': 'success',
                'connection_info': {
                    'current': connection_data,
                    'total_connections': total_connections,
                    'recent_connections': connection_history[-5:]  # 最近5条记录
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to handle connection: {str(e)}'
            }

    def get_ip_info(self, ip):
        """获取指定IP的完整连接信息"""
        try:
            total_connections = self.database.get_ip_stats(ip)
            connection_history = self.database.get_ip_history(ip)

            return {
                'status': 'success',
                'ip_info': {
                    'ip': ip,
                    'total_connections': total_connections,
                    'connection_history': connection_history
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to get IP info: {str(e)}'
            }

    def create_chat(self, users):
        try:
            print(f"MessageHandler: Creating chat for users: {users}")

            if not users or len(users) < 2:
                print("MessageHandler: Invalid number of users")
                return {
                    'status': 'error',
                    'message': 'At least 2 users are required'
                }

            existing_group = self.database.find_existing_group(users)
            if existing_group:
                print(f"MessageHandler: Found existing group {existing_group}")
                return {
                    'status': 'success',
                    'group_id': existing_group,
                    'message': 'Using existing group'
                }

            self.current_group_id += 1
            group_id = str(self.current_group_id)

            print(f"MessageHandler: Creating new group {group_id}")
            if self.database.create_group(group_id, users):
                self.save_current_group_id()
                print(f"MessageHandler: Group {group_id} created successfully")
                return {
                    'status': 'success',
                    'group_id': group_id,
                    'message': 'New group created'
                }
            else:
                print("MessageHandler: Failed to create group")
                return {
                    'status': 'error',
                    'message': 'Failed to create group'
                }

        except Exception as e:
            print(f"MessageHandler: Error in create_chat: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }

    def handle_message(self, sender, group_id, message, ip, connection_count):
        try:
            group_users = self.database.get_group_users(group_id)
            if not group_users:
                return {
                    'status': 'error',
                    'message': 'Group does not exist'
                }

            if sender not in group_users:
                return {
                    'status': 'error',
                    'message': 'User not in group'
                }

            timestamp = time.time()
            message_data = {
                'sender': sender,
                'timestamp': timestamp,
                'message': message
            }

            # 保存消息时包含IP和连接次数信息
            self.database.save_message(group_id, message_data, ip, connection_count)

            return {
                'status': 'success',
                'type': 'new_message',
                'group_id': group_id,
                'message_data': message_data
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to handle message: {str(e)}'
            }

    def get_chat_history(self, username, group_id):
        try:
            group_users = self.database.get_group_users(group_id)
            if not group_users:
                return {
                    'status': 'error',
                    'message': 'Group does not exist'
                }

            if username not in group_users:
                return {
                    'status': 'error',
                    'message': 'User not in group'
                }

            messages = self.database.get_messages(group_id)
            return {
                'status': 'success',
                'messages': messages
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to get chat history: {str(e)}'
            }