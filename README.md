# kylechat

C++ 仿微信即时聊天项目

## 项目结构

```
kylechat/
├── client/                   # Qt 桌面客户端
│   ├── kylechat.pro           # Qt 项目文件
│   ├── main.cpp               # 入口
│   ├── chatdialog.*            # 聊天主窗口
│   ├── logindialog.*           # 登录界面
│   ├── registerdialog.*        # 注册界面
│   └── ...
├── server/                   # 后端服务
│   ├── ChatServer/            # 聊天服务器（C++ gRPC）
│   ├── ChatServer2/           # 聊天服务器2
│   ├── GateServer/            # 网关服务器（HTTP + gRPC）
│   ├── StatusServer/          # 状态服务器（gRPC）
│   ├── VarifyServer/          # 验证服务器（Node.js）
│   └── TEST_CHAT/             # 测试脚本
└── README.md
```

## 构建说明

### 后端
各服务为独立的 Visual Studio 项目，分别打开对应 .sln 编译。

### 前端
```bash
cd client
qmake kylechat.pro
mingw32-make
```
