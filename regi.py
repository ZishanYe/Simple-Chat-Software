import tkinter as tk
import json
import socket
from tkinter import messagebox, ttk


def submit():
    # 获取表单数据
    nickname = nickname_entry.get()
    qq_number = qq_entry.get()
    password = password_entry.get()
    confirm_password = confirm_password_entry.get()
    phone = phone_entry.get()
    gender = gender_var.get()
    birth_year = year_combobox.get()
    birth_month = month_combobox.get()
    birth_day = day_combobox.get()

    # 简单验证
    if not all([nickname, qq_number, password, confirm_password, phone]):
        messagebox.showerror("错误", "请填写所有必填字段")
        return

    if password != confirm_password:
        messagebox.showerror("错误", "两次输入的密码不一致")
        return

    # 这里可以添加更多验证逻辑

    # 显示注册信息（实际应用中应该发送到服务器）
    info = f"""
    注册信息:
    昵称: {nickname}
    QQ号: {qq_number}
    密码: {'*' * len(password)}
    手机号: {phone}
    性别: {gender}
    生日: {birth_year}年{birth_month}月{birth_day}日
    """
    messagebox.showinfo("注册信息", info)
    # 实际应用中这里应该调用注册API
    # 打包要发给服务器的数据
    usr_regi_info = { }
    usr_regi_info['qq_number'] = qq_number
    usr_regi_info['password'] = password
    # 在submit函数中，修改这行：
    usr_regi_info['friend_list'] = []  # 改为空列表，而不是 ["QQ安全中心"]
    usr_regi_info['status'] = "register"
    usr_regi_info['nickname'] = nickname

    data_to_send = json.dumps(usr_regi_info).encode('utf-8')
    sk = socket.socket()
    # 连接服务器
    sk.connect(("127.0.0.1", 8999))
    sk.sendall(data_to_send)
    #-----上面是已经将注册数据发送给服务器-----
    #等待服务器返回此账号是否存在，能否注册
    accept_signal = sk.recv(1024).decode('utf-8')
    if accept_signal == "id_exist_False":
        messagebox.showerror("错误","此号码已存在，请重新输入")
        return
    if accept_signal == "id_exist_True":
        success_info = f"注册成功！\n昵称: {nickname}\nQQ号: {qq_number}"
        messagebox.showinfo("注册成功", success_info)
        # 关闭注册窗口
        root.destroy()
        # 重新打开登录界面
        import main  # 导入main模块
        main.start_login_window()  # 调用登录窗口函数
        return

# 创建主窗口
root = tk.Tk()
root.title("QQ注册")
root.geometry("400x600")

# 设置样式
style = ttk.Style()
style.configure('TLabel', font=('Microsoft YaHei', 10))
style.configure('TButton', font=('Microsoft YaHei', 10))

# 标题
title_label = ttk.Label(root, text="QQ注册", font=('Microsoft YaHei', 16, 'bold'))
title_label.pack(pady=10)

# 创建表单框架
form_frame = ttk.Frame(root)
form_frame.pack(padx=20, pady=10, fill=tk.X)

# 昵称
ttk.Label(form_frame, text="昵称:").grid(row=0, column=0, sticky=tk.W, pady=5)
nickname_entry = ttk.Entry(form_frame)
nickname_entry.grid(row=0, column=1, sticky=tk.EW, pady=5)

# QQ号
ttk.Label(form_frame, text="QQ号:").grid(row=1, column=0, sticky=tk.W, pady=5)
qq_entry = ttk.Entry(form_frame)
qq_entry.grid(row=1, column=1, sticky=tk.EW, pady=5)

# 密码
ttk.Label(form_frame, text="密码:").grid(row=2, column=0, sticky=tk.W, pady=5)
password_entry = ttk.Entry(form_frame, show="*")
password_entry.grid(row=2, column=1, sticky=tk.EW, pady=5)

# 确认密码
ttk.Label(form_frame, text="确认密码:").grid(row=3, column=0, sticky=tk.W, pady=5)
confirm_password_entry = ttk.Entry(form_frame, show="*")
confirm_password_entry.grid(row=3, column=1, sticky=tk.EW, pady=5)

# 手机号
ttk.Label(form_frame, text="手机号:").grid(row=4, column=0, sticky=tk.W, pady=5)
phone_entry = ttk.Entry(form_frame)
phone_entry.grid(row=4, column=1, sticky=tk.EW, pady=5)

# 性别
ttk.Label(form_frame, text="性别:").grid(row=5, column=0, sticky=tk.W, pady=5)
gender_frame = ttk.Frame(form_frame)
gender_frame.grid(row=5, column=1, sticky=tk.W)
gender_var = tk.StringVar(value="男")
ttk.Radiobutton(gender_frame, text="女", variable=gender_var, value="女").pack(side=tk.LEFT)
ttk.Radiobutton(gender_frame, text="男", variable=gender_var, value="男").pack(side=tk.LEFT)

# 生日
ttk.Label(form_frame, text="生日:").grid(row=6, column=0, sticky=tk.W, pady=5)
birth_frame = ttk.Frame(form_frame)
birth_frame.grid(row=6, column=1, sticky=tk.W)

# 年份选择
year_combobox = ttk.Combobox(birth_frame, width=5, values=[str(y) for y in range(1900, 2024)])
year_combobox.set("2000")
year_combobox.pack(side=tk.LEFT)

ttk.Label(birth_frame, text="年").pack(side=tk.LEFT)

# 月份选择
month_combobox = ttk.Combobox(birth_frame, width=3, values=[f"{m:02d}" for m in range(1, 13)])
month_combobox.set("01")
month_combobox.pack(side=tk.LEFT)

ttk.Label(birth_frame, text="月").pack(side=tk.LEFT)

# 日选择
day_combobox = ttk.Combobox(birth_frame, width=3, values=[f"{d:02d}" for d in range(1, 32)])
day_combobox.set("01")
day_combobox.pack(side=tk.LEFT)

ttk.Label(birth_frame, text="日").pack(side=tk.LEFT)

# 注册按钮
submit_button = ttk.Button(root, text="立即注册", command=submit)
submit_button.pack(pady=20)

# 协议复选框
agreement_var = tk.IntVar()
agreement_check = ttk.Checkbutton(root, text="我已阅读并同意相关服务条款和隐私政策", variable=agreement_var)
agreement_check.pack()

# 调整列权重
form_frame.columnconfigure(1, weight=1)

root.mainloop()