import tkinter as tk
import tkinter.messagebox
import pickle
import json
import socket
from friend_window import FriendWindow

# 窗口
def start_login_window():
    # 窗口
    login_win = tk.Tk()
    login_win.title("聊天登录窗口")
    sw = login_win.winfo_screenwidth()
    sh = login_win.winfo_screenheight()
    w = 690
    h = 500
    x = (sw - w) / 2
    y = (sh - h) / 2
    login_win.geometry("%dx%d+%d+%d" % (w, h, x, y))
    login_win.resizable(0, 0)

    # 图片，自行编辑，图片大小：690x300
    login_benner = tk.PhotoImage(file='./images/banner.png')
    imgLabel = tk.Label(login_win, image=login_benner)
    imgLabel.place(x=0, y=0)
    # 标签 用户密码
    tk.Label(login_win, text="用户名：").place(x=200, y=320)
    tk.Label(login_win, text="密  码：").place(x=200, y=360)

    # 文本框 用户名
    var_usr_name = tk.StringVar()
    entry_usr_name = tk.Entry(login_win, textvariable=var_usr_name)
    entry_usr_name.place(x=260, y=320)

    # 文本框 密码
    var_usr_pwd = tk.StringVar()
    entry_usr_pwd = tk.Entry(login_win, textvariable=var_usr_pwd, show="*")
    entry_usr_pwd.place(x=260, y=360)


    def usr_login():
        sk = socket.socket()
        # 连接服务器
        sk.connect(("127.0.0.1", 8999))
        client = {}  # 打包发送给服务器的数据
        usr_name = var_usr_name.get()
        usr_pwd = var_usr_pwd.get()

        if usr_name == '' or usr_pwd == '':
            tk.messagebox.showerror(message="用户名密码不能为空")
            return  # 添加return，避免空值继续执行

        client["qq_number"] = usr_name
        client["password"] = usr_pwd
        client["status"] = "login"
        data_to_send = json.dumps(client).encode("utf-8")
        sk.sendall(data_to_send)
        # ==========上面是已经将登陆数据发送给了服务器
        # ==========下面是已经将服务器返回的数据进行接收
        # 1.是否登录成功的信号 2.好友列表
        accept_signal = sk.recv(1024).decode('utf-8')
        accept_frd_list = sk.recv(1024).decode('utf-8')
        try:
            frd_list = json.loads(accept_frd_list)
        except Exception:
            frd_list = []

        if accept_signal == "login_True":
            print("当前窗体消除，弹出好友列表界面", frd_list)
            login_win.destroy()

            # 确保frd_list是列表
            try:
                if isinstance(frd_list, str):
                    frd_list = json.loads(frd_list)
            except Exception as e:
                print(f"解析好友列表失败: {e}")
                frd_list = []

            friend_list_app = FriendWindow(sk, usr_name, frd_list)
            friend_list_app.run()

        if accept_signal == "login_False":
            tk.messagebox.showerror(message="用户名或密码错误！请重新输入")
            sk.close()  # 关闭连接


    def usr_regi():
        login_win.destroy()  # 先关闭登录窗口
        # 导入regi模块并执行
        import regi
        # regi模块会自动运行注册窗口
        # 注册成功后，regi会调用这个函数重新打开登录窗口


    # 登录
    bt_login = tk.Button(login_win, text="登录(Login)", command=usr_login)
    bt_login.place(x=202, y=400)
    bt_quit = tk.Button(login_win, text="退出(Exit)", command=login_win.destroy)
    bt_quit.place(x=350, y=400)
    bt_regi = tk.Button(login_win, text="注册(register)", command=usr_regi)
    bt_regi.place(x=270, y=450)

    # 提示标签
    tsLabel = tk.Label(login_win,
                       text="聊天登录界面 for Python Tkinter",
                       fg="red")
    tsLabel.pack(side=tk.BOTTOM, expand='yes', anchor='se')
    login_win.mainloop()

# 如果直接运行main.py，就启动登录窗口
if __name__ == "__main__":
    start_login_window()