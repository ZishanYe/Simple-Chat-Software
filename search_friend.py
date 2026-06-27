import json
import tkinter as tk
from tkinter import messagebox


class SearchFriend:
    def __init__(self, con_sk,my_usr_id):

        self.root = tk.Tk()
        self.root.title("查找添加好友")
        self.root.geometry("300x200")
        self.root.resizable(False, False)  # 禁止调整窗口大小
        self.con_sk = con_sk
        self.my_usr_id = my_usr_id
        self.create_widgets()

    def create_widgets(self):
        """创建界面元素"""
        # 标题
        self.title_label = tk.Label(self.root, text="查找添加好友", font=("Arial", 14, "bold"))
        self.title_label.pack(pady=10)

        # 输入框架
        self.input_frame = tk.Frame(self.root)
        self.input_frame.pack(pady=10)

        # 输入标签
        self.input_label = tk.Label(self.input_frame, text="输入用户ID:")
        self.input_label.pack(side=tk.LEFT)

        # 输入框
        self.entry = tk.Entry(self.input_frame, width=15)
        self.entry.pack(side=tk.LEFT, padx=5)

        # 搜索按钮
        self.search_button = tk.Button(self.input_frame, text="搜索", command=self.search_user)
        self.search_button.pack(side=tk.LEFT, padx=5)

        # 结果显示标签
        self.result_label = tk.Label(self.root, text="", font=("Arial", 10))
        self.result_label.pack(pady=10)

        # 添加好友按钮（初始不显示）
        self.add_button = tk.Button(self.root, text="添加好友", command=self.add_friend)

    def search_user(self):
        """搜索用户"""
        search_info = {}
        search_des_id = self.entry.get().strip()
        search_info["qq_number"] = self.my_usr_id
        search_info["search_dst_id"] = search_des_id
        search_info["status"] = "add_frd_command"
        data_to_send = json.dumps(search_info).encode("utf-8")
        self.con_sk.sendall(data_to_send)
        messagebox.showinfo("添加好友的请求已发送")


    # 让friend_window来调用这个函数，更新查找界面
    def find_success(self):
        self.result_label.config(text=f"找到用户: {self.entry.get().strip()}", fg="green")
        self.add_button.pack(pady=5)
        self.root.update()

    # 让friend_window来调用这个函数，更新查找界面
    def find_false(self):
        self.result_label.config(text="未找到该用户,或者其未在线", fg="red")
        self.root.update()

    def add_friend(self):
        """添加好友"""
        pass


    def run(self):
        """主函数"""
        #一定要mainloop，否则窗体只会显示一瞬间
        self.root.mainloop()