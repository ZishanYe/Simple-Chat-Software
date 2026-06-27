#!/usr/bin/python
# encoding=utf8
import sys
import threading
import tkinter as tk
from tkinter import ttk
import json
from tkinter import messagebox
from chat_win import  Chat_win
from  search_friend import SearchFriend

class FriendWindow:
    def __init__(self, con_sk, usr_id, frd_list):
        self.con_sk = con_sk
        self.usr_id = usr_id
        self.frd_list = frd_list
        # ============
        self.search_friend = None
        self.chat_window = None
        self.fri_tree1 = None
        self.chat_content = {}
        # ============
        self.root = tk.Tk()
        self.setup_window()
        self.create_widgets()

    def setup_window(self):
        """设置窗口属性"""

        self.root.title("用户" + self.usr_id + " - 的聊天界面")

        # 聊天界面大小
        w = 300
        h = 700
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = 200
        y = (sh - h) / 2
        self.root.geometry("%dx%d+%d+%d" % (w, h, x, y))
        self.root.resizable(0, 0)

    def create_widgets(self):
        """创建界面组件"""
        # 创建树形列表
        self.fri_list = ttk.Treeview(self.root, height=15, show="tree")
        self.fri_list.place(x=50, y=100)

        # 好友分组
        self.create_friend_groups()

        # 绑定双击事件
        self.fri_list.bind('<Double-1>', self.double_selected)
        self.fri_list.pack(expand=True, fill=tk.X)

        # 好友按钮
        self.fri_btn = tk.Button(self.root, text="好友")
        self.fri_btn.place(x=10, y=2)

        # 群按钮
        self.cla_btn = tk.Button(self.root, text="群聊")
        self.cla_btn.place(x=70, y=2)

        # 添加好友
        self.into_fri_btn = tk.Button(self.root, text="添加好友", command=self.search_friend_fun)
        self.into_fri_btn.place(x=130, y=2)

        # 搜索好友
        self.l1 = tk.Label(self.root, text="查找好友:")
        self.l1.place(x=10, y=671)

        # 搜索框
        self.e1 = tk.Entry(self.root, width=12)
        self.e1.place(x=80, y=670)

        # 搜索按钮
        self.search_btn = tk.Button(self.root, text="搜索")
        self.search_btn.place(x=190, y=670)

        # 菜单
        self.menu_btn = tk.Button(self.root, text="设置")
        self.menu_btn.place(x=256, y=670)
        # ===========配置闪烁标签样式==============
        self.fri_list.tag_configure("blinking", foreground="red")

    def create_friend_groups(self):
        # 好友分组
        # 1
        self.fri_tree1 = self.fri_list.insert('', 0, 'frist', text='好友列表', values=("1"))
        for i,fri_name in enumerate(self.frd_list):
            self.fri_list.insert(self.fri_tree1, i, f'00{i+1}', text=fri_name, values=(str(i+2)))


    # 添加好友
    def search_friend_fun(self):
        # 新建一个添加好友的窗体
        self.search_friend = SearchFriend(self.con_sk, self.usr_id)
        self.search_friend.run()

    # 双击好友进行聊天
    def double_selected(self, event):
        """好友列表双击事件"""
        for item in self.fri_list.selection():
            chat_duifang_id = self.fri_list.item(item, "text")  # 获取双击的好友id

            # 创建聊天窗口
            new_window = tk.Toplevel(self.root)
            new_window.title("与 " + chat_duifang_id + " 的聊天")

            # 把信息传进新窗体所对应的对象
            self.chat_window = Chat_win(new_window, self.con_sk, self.usr_id, chat_duifang_id,
                                        self.chat_content)
            self.chat_window.run()

    def handle_recv(self):
        while(1):
            data_rcv = self.con_sk.recv(1024).decode('utf-8')
            if data_rcv == "search_ext_T":
                self.search_friend.find_success()
            elif data_rcv == "search_ext_F":
                self.search_friend.find_false()
            else:
                data_rcv = json.loads(data_rcv)
                if data_rcv["status"] == "other_add_u":
                    #messagebox.askokcancel,是否同意好友申请
                    add_result = tk.messagebox.askokcancel("好友请求", data_rcv["qq_number"]+"要添加你，是否同意")
                    if add_result == True:
                        tk.messagebox.showinfo("添加成功",f"恭喜您成功添加{data_rcv['qq_number']}")
                        self.frd_list.append(data_rcv["qq_number"])
                        #清空原本界面的好友树
                        children = self.fri_list.get_children(self.fri_tree1)
                        if children:
                            self.fri_list.delete(*children)
                        #重新构建好友树
                        for i, fri_name in enumerate(self.frd_list):
                            self.fri_list.insert(self.fri_tree1, i, f'00{i + 1}', text=fri_name, values=(str(i + 2)))
                    #==========⬆️同意，刷新自己
                    #==========⬇️刷新对方
                    data_to_send = {}
                    data_to_send["beitongyi_qq_number"] = data_rcv["qq_number"]
                    data_to_send["tongyi_qq_number"] = self.usr_id
                    data_to_send["status"] = "acpt_frd_request"
                    data_to_send = json.dumps(data_to_send).encode('utf-8')
                    self.con_sk.sendall(data_to_send)
                if data_rcv["status"] == "other_acpt_ur_add":
                    tk.messagebox.showinfo("好友验证通过",f"{data_rcv['tongyi_qq_number']}通过了你的朋友验证请求" )
                    self.frd_list.append(data_rcv["tongyi_qq_number"])
                    # 清空原本界面好友树
                    children = self.fri_list.get_children(self.fri_tree1)
                    if children:
                        self.fri_list.delete(*children)
                    # 构建新的好友树
                    for i, fri_name in enumerate(self.frd_list):
                        self.fri_list.insert(self.fri_tree1, i, f'00{i + 1}', text=fri_name, values=(str(i + 2)))

                if data_rcv["status"] == "other_chat_u":
                    print(data_rcv["src_id"] + "要与你聊天")
                    # 我们要把聊天信息做成字典
                    # chat_content = {qq1:"你好"，qq2："我的消息"}
                    self.chat_content[data_rcv["src_id"]] = data_rcv["chat_content"]
                    try:
                        self.chat_window.update_chat_content(self.chat_content[data_rcv["src_id"]])
                    except Exception as e:
                        print(f"暂时还没有双击窗体看新消息{e}")

    def run(self):
        client_thread = threading.Thread(
            target=self.handle_recv
        )
        client_thread.start()
        # 界面主体循环
        self.root.mainloop()
