import socket
import json
import sqlite3
import threading
from base64 import encode

client_ol_info = {}
def handle_client(client_socket, client_address, data_rcv_client):
    conn = sqlite3.connect('user_data.db')
    cursor = conn.cursor()
    client_id = data_rcv_client["qq_number"]
    #存储在线的用户
    client_ol_info[client_id] = (client_socket,client_address)
    print(client_ol_info)
    if data_rcv_client["status"] == "register": #状态是注册
        #判断qq是否存在于服务器数据库
        if check_qq_number_exists(client_id,client_socket):
            client_socket.sendall(bytes("id_exist_False",encoding = 'utf-8'))
        else:
            store_user_data(data_rcv_client)
            client_socket.sendall(bytes("id_exist_True",encoding = 'utf-8'))

    elif data_rcv_client["status"] == "login":
        if qq_and_pwd_correct(client_id, data_rcv["password"]):
            print("账号密码正确，可以登录")
            client_socket.sendall(bytes("login_True", encoding='utf-8'))
            cursor.execute('SELECT friend_list FROM users WHERE qq_number = ? ', (client_id,))
            result = cursor.fetchone()
            # 发送好友列表（确保从数据库读取）
            if result and result[0]:
                client_socket.sendall(bytes(result[0], encoding='utf-8'))
            else:
                client_socket.sendall(bytes("[]", encoding='utf-8'))  # 空列表
            #===================不断接收各种来自当前登录用户的信息=================
            while (1):
                data_urs = client_socket.recv(1024).decode('utf-8')
                data_urs = json.loads(data_urs)
                if data_urs["status"] == "reach_frd_exist":
                    #对比在线的字典，看要搜索的人是否在线
                    if data_urs["search_dst_id"] in client_ol_info.keys():
                        print("查找成功")
                        client_socket.sendall(bytes("search_ext_T", encoding='utf-8'))
                    else:
                        client_socket.sendall(bytes("search_ext_F", encoding='utf-8'))
                        print("查找失败")
                #A要添加B为好友的请求，把该请求转发给B
                if data_urs["status"] == "add_frd_command":
                    data_urs["status"] = "other_add_u"
                    data_to_send = json.dumps(data_urs).encode('utf-8')
                    target_socket = client_ol_info[data_urs["search_dst_id"]][0]
                    target_socket.sendall(data_to_send)
                    # B同意，把指令发送给A
                if data_urs["status"] == "acpt_frd_request":
                    # 获取双方QQ号
                    beitongyi_qq = data_urs["beitongyi_qq_number"]  # 被同意方（发起请求方）
                    tongyi_qq = data_urs["tongyi_qq_number"]  # 同意方

                    # 更新数据库中的好友列表
                    try:
                        conn = sqlite3.connect('user_data.db')
                        cursor = conn.cursor()

                        #获取同意方的好友列表并添加新好友
                        cursor.execute('SELECT friend_list FROM users WHERE qq_number = ?', (tongyi_qq,))
                        result = cursor.fetchone()
                        if result:
                            tongyi_friends = json.loads(result[0]) if result[0] else []
                            if beitongyi_qq not in tongyi_friends:
                                tongyi_friends.append(beitongyi_qq)
                                cursor.execute('UPDATE users SET friend_list = ? WHERE qq_number = ?',
                                               (json.dumps(tongyi_friends), tongyi_qq))

                        # 获取被同意方的好友列表并添加新好友
                        cursor.execute('SELECT friend_list FROM users WHERE qq_number = ?', (beitongyi_qq,))
                        result = cursor.fetchone()
                        if result:
                            beitongyi_friends = json.loads(result[0]) if result[0] else []
                            if tongyi_qq not in beitongyi_friends:
                                beitongyi_friends.append(tongyi_qq)
                                cursor.execute('UPDATE users SET friend_list = ? WHERE qq_number = ?',
                                               (json.dumps(beitongyi_friends), beitongyi_qq))

                        conn.commit()
                        print(f"已更新 {tongyi_qq} 和 {beitongyi_qq} 的好友列表到数据库")
                    except Exception as e:
                        print(f"更新好友列表到数据库失败: {e}")

                    # 转发同意消息给被同意方
                    data_urs["status"] = "other_acpt_ur_add"
                    data_to_send = json.dumps(data_urs).encode('utf-8')
                    target_socket = client_ol_info[beitongyi_qq][0]
                    target_socket.sendall(data_to_send)
                if data_urs["status"] == "start_chat":
                    print(data_urs["src_id"] + "要与" + data_urs["dst_id"] + "聊天")
                    # if 判断当前要聊天的用户否在线
                    if data_urs["dst_id"] in client_ol_info.keys():
                        data_urs["status"] = "other_chat_u"
                        data_to_send = json.dumps(data_urs).encode('utf-8')
                        target_socket = client_ol_info[data_urs["dst_id"]][0]
                        target_socket.sendall(data_to_send)
                    else:
                        print("当前不在线")
                        pass
        else:
            print("账号密码错误！")
            client_socket.sendall(bytes("login_False", encoding='utf-8'))
            client_socket.sendall(bytes("占位符", encoding='utf-8'))


def qq_and_pwd_correct(qq_number,qq_pwd):
    try:
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM users WHERE qq_number = ? AND password = ?', (qq_number,qq_pwd))
        # 获取结果
        result = cursor.fetchone()
        exists = result[0] > 0

        return exists
    except Exception as e:
        print("登录错误",e)
        return False


def update_friend_list(qq_number, friend_list):
    #更新用户的好友列表到数据库
    try:
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()

        # 将好友列表转换为JSON字符串
        friend_list_json = json.dumps(friend_list)

        # 更新数据库
        cursor.execute('UPDATE users SET friend_list = ? WHERE qq_number = ?',(friend_list_json, qq_number))
        conn.commit()
        print(f"用户 {qq_number} 的好友列表已更新")
        return True
    except Exception as e:
        print(f"更新好友列表错误: {e}")
        return False

def store_user_data(data):
    try:
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nickname TEXT NOT NULL,
                qq_number TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                friend_list TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')

        # 将好友列表转换为JSON字符串存储
        friend_list_json = json.dumps(data.get("friend_list"))

        # 插入数据
        cursor.execute('''
            INSERT INTO users (nickname, qq_number, password, friend_list)
            VALUES (?, ?, ?, ?)
            ''', (data["nickname"], data["qq_number"], data["password"], friend_list_json))

        conn.commit()
        print("数据插入成功！")

    except sqlite3.IntegrityError:
        print("错误：QQ号已存在！")
    except Exception as e:
        print(f"发生错误：{e}")

def check_qq_number_exists(qq_number,client_socket):
    try:
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nickname TEXT NOT NULL,
                        qq_number TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        friend_list TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    ''')
        cursor.execute('SELECT COUNT(*) FROM users WHERE qq_number = ?', (qq_number,))

        # 获取结果
        result = cursor.fetchone()
        exists = result[0] > 0

        return exists
    except Exception as e:
        print("查询错误",e)
        return False

sk = socket.socket()

# 绑定ip和端口
sk.bind(("0.0.0.0", 8999))

# 设置监听，排队队列客户端数
sk.listen(10)

try :
    # recv接收客户端的内容，接收到的是bytes类型数据
    while 1:
        client_socket, client_address = sk.accept()
        data_rcv = client_socket.recv(1024).decode('utf-8')
        data_rcv = json.loads(data_rcv)
        print(data_rcv)

        client_thread = threading.Thread(
            target=handle_client,
            args=(client_socket,client_address,data_rcv))
        client_thread.start()

except Exception :
    print("服务器正在关闭")
finally:
    sk.close()