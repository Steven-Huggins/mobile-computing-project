from idlelib.squeezer import count_lines_with_wrapping

from client import Client
import time

def test_chat_system():
    # 创建两个客户端
    client1 = Client()
    client2 = Client()
    client3 = Client()

    print("Testing registration...")
    # 测试注册
    print(client1.register("user1", "pass1"))
    time.sleep(0.5)  # 添加延时
    print(client2.register("user2", "pass2"))
    time.sleep(0.5)
    print(client3.register("user3", "pass3"))
    time.sleep(0.5)
    # 测试重复注册
    print(client1.register("user1", "pass1"))
    time.sleep(0.5)

    print("\nTesting login...")
    # 测试登录
    print(client1.login("user1", "pass1"))
    time.sleep(0.5)
    print(client2.login("user2", "pass2"))
    time.sleep(0.5)
    print(client3.login("user3", "pass3"))
    time.sleep(0.5)
    # 测试错误密码
    #print(client1.login("user1", "wrongpass"))
    time.sleep(0.5)

    # 启动消息接收线程
    client1.start_receive_messages()
    client2.start_receive_messages()
    client3.start_receive_messages()
    time.sleep(1)  # 等待线程启动

    print("\n++Testing private chat...")
    try:
        # 测试私聊（两人群组）
        response = client1.create_chat(["user1", "user2"])
        if response and response.get('status') == 'success' and (response.get('message')=="New group created" or response.get('message')=="Using existing group"):
            print("private chat group create!")
            print("response:",response)
            private_group_id = response['group_id']
            print(f"++Private chat created with group_id: {private_group_id}")

            # 发送私聊消息
            print(client1.send_message(private_group_id, "++Hello user2!"))
            time.sleep(0.5)
            print(client2.send_message(private_group_id, "++Hi user1!"))
            time.sleep(0.5)

        else:
            print("Failed to create private chat:", response)
    except Exception as e:
        print(f"Error in private chat testing: {e}")

    time.sleep(1)
    print("\n++Testing group chat...")

    try:
        # 测试群聊（三人群组）
        response = client1.create_chat(["user1", "user2", "user3"])
        if response and response.get('status') == 'success' and  (response.get('message')=="New group created" or response.get('message')=="Using existing group"):
            group_id = response['group_id']
            print(f"++Group chat created with group_id: {group_id}")

            # 发送群聊消息
            print(client1.send_message(group_id, "++Hello everyone!"))
            time.sleep(0.5)
            print(client2.send_message(group_id, "++Hi all!"))
            time.sleep(0.5)
            print(client3.send_message(group_id, "++Hey guys!"))
            time.sleep(0.5)
        else:
            print("Failed to create group chat:", response)
    except Exception as e:
        print(f"Error in group chat testing: {e}")

    # 等待消息传递
    time.sleep(2)

    print("\nTesting chat history...")
    try:
        # 测试获取聊天记录
        print("Private chat history:")
        print(client1.get_history(private_group_id))
        time.sleep(0.5)
        print("\nGroup chat history:")
        print(client1.get_history(group_id))
        time.sleep(0.5)
    except Exception as e:
        print(f"Error in getting chat history: {e}")

    # 测试重复创建相同成员的群组
    print("\nTesting duplicate group creation...")
    try:
        response = client2.create_chat(["user1", "user2"])
        print(f"Trying to create duplicate group: {response}")
        time.sleep(0.5)
    except Exception as e:
        print(f"Error in duplicate group testing: {e}")

    # 清理
    print("\nClosing connections...")
    client1.close()
    client2.close()
    client3.close()

    def __del__(self):
        """析构函数，在对象被销毁时自动调用"""
        print("\n正在关闭服务器...")
        # 关闭所有客户端连接
        for client_socket in self.clients.values():
            try:
                client_socket.close()
            except:
                pass
        # 关闭服务器socket
        try:
            self.server_socket.close()
        except:
            pass
        print("服务器已关闭")
if __name__ == "__main__":
    test_chat_system()