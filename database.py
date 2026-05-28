import json
import os
from datetime import datetime


class Database:
    def __init__(self):
        self.users_file = "users.txt"
        self.groups_file = "groups.txt"
        self.connections_file = "connections.txt"
        self.ip_stats_file = "ip_stats.txt"
        self.ensure_files_exist()
        print("Database initialized")

    def ensure_files_exist(self):
        files = [
            self.users_file,
            self.groups_file,
            self.connections_file,
            self.ip_stats_file
        ]
        for file in files:
            if not os.path.exists(file):
                with open(file, 'w') as f:
                    json.dump({}, f)

    def log_connection(self, ip, username=None):
        # 更新IP统计
        ip_stats = self.read_ip_stats()
        if ip in ip_stats:
            ip_stats[ip] += 1
        else:
            ip_stats[ip] = 1
        self.write_ip_stats(ip_stats)

        # 记录连接信息
        connections = self.read_connections()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        connection_data = {
            'ip': ip,
            'timestamp': timestamp,
            'total_connections': ip_stats[ip],
            'username': username
        }

        if ip not in connections:
            connections[ip] = []
        connections[ip].append(connection_data)

        self.write_connections(connections)

        return connection_data

    def get_ip_history(self, ip):
        connections = self.read_connections()
        return connections.get(ip, [])

    def get_ip_stats(self, ip):
        ip_stats = self.read_ip_stats()
        return ip_stats.get(ip, 0)

    def read_ip_stats(self):
        with open(self.ip_stats_file, 'r') as f:
            return json.load(f)

    def write_ip_stats(self, stats):
        with open(self.ip_stats_file, 'w') as f:
            json.dump(stats, f)

    def read_connections(self):
        with open(self.connections_file, 'r') as f:
            return json.load(f)

    def write_connections(self, connections):
        with open(self.connections_file, 'w') as f:
            json.dump(connections, f)

    def register_user(self, username, password):
        users = self.read_users()
        if username in users:
            return {'status': 'error', 'message': 'Username already exists'}

        users[username] = password
        self.write_users(users)
        return {'status': 'success', 'message': 'Registration successful'}

    def verify_user(self, username, password):
        users = self.read_users()
        if username not in users:
            return {'status': 'error', 'message': 'User does not exist'}
        if users[username] != password:
            return {'status': 'error', 'message': 'Incorrect password'}
        return {'status': 'success', 'message': 'Login successful'}

    def read_users(self):
        with open(self.users_file, 'r') as f:
            return json.load(f)

    def write_users(self, users):
        with open(self.users_file, 'w') as f:
            json.dump(users, f)

    def read_groups(self):
        with open(self.groups_file, 'r') as f:
            return json.load(f)

    def write_groups(self, groups):
        try:
            print(f"Writing groups to file: {groups}")
            with open(self.groups_file, 'w') as f:
                json.dump(groups, f)
            print("Groups written successfully")
        except Exception as e:
            print(f"Error writing groups: {e}")
            raise

    def create_group(self, group_id, users):
        try:
            print(f"Database: Creating group {group_id} with users: {users}")
            groups = self.read_groups()
            groups[str(group_id)] = sorted(users)
            self.write_groups(groups)

            chat_file = f"group{group_id}.txt"
            with open(chat_file, 'w') as f:
                json.dump([], f)

            print(f"Database: Group {group_id} created successfully")
            return True

        except Exception as e:
            print(f"Database: Error creating group: {e}")
            return False

    def get_group_users(self, group_id):
        groups = self.read_groups()
        return groups.get(str(group_id), [])

    def find_existing_group(self, users):
        try:
            print(f"Searching for existing group with users: {users}")
            groups = self.read_groups()
            users_set = set(users)
            for group_id, group_users in groups.items():
                if set(group_users) == users_set:
                    print(f"Found existing group: {group_id}")
                    return group_id
            print("No existing group found")
            return None
        except Exception as e:
            print(f"Error finding existing group: {e}")
            return None

    def save_message(self, group_id, message_data, ip, connection_count):
        filename = f"group{group_id}.txt"
        try:
            with open(filename, 'r') as f:
                messages = json.load(f)
        except FileNotFoundError:
            messages = []

        # 在消息数据中添加IP和连接次数信息
        message_data.update({
            'ip': ip,
            'connection_count': connection_count
        })

        messages.append(message_data)
        with open(filename, 'w') as f:
            json.dump(messages, f)

    def get_messages(self, group_id):
        filename = f"group{group_id}.txt"
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []


if __name__ == "__main__":
    database = Database()