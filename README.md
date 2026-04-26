# ChatGLM Fine-Tuning System

基于ChatGLM大模型微调的智能对话系统，支持数据库文件上传、自动数据处理、模型训练和智能对话功能。

An intelligent dialogue system based on ChatGLM fine-tuning, supporting database file upload, automatic data processing, model training, and intelligent conversation.

## 系统架构 | System Architecture

![系统架构图](images/一张图看懂chatbot打造平台.png)

## 项目简介 | Project Overview

本项目是一个完整的大语言模型微调和应用系统，主要功能包括：

- 数据库文件上传和解析
- 自动数据清洗和预处理
- ChatGLM模型微调训练
- 基于微调模型的智能对话
- 用户认证和权限管理

This is a complete large language model fine-tuning and application system with the following features:

- Database file upload and parsing
- Automatic data cleaning and preprocessing
- ChatGLM model fine-tuning
- Intelligent dialogue based on fine-tuned models
- User authentication and permission management

### 核心特性 | Key Features

#### 低门槛与用户友好 | User-Friendly Interface
![低门槛与用户友好](images/低门槛与用户友好.png)

#### 数据安全 | Data Security
![数据安全](images/数据安全.png)

#### LoRA与模型量化 | LoRA & Model Quantization
![LoRA与模型量化](images/lora与模型量化.png)

## 项目结构 | Project Structure

```
ChatGLM-FineTuning-System/
├── backend/              # Django后端服务
│   ├── my_test/         # Django项目配置
│   ├── savefile/        # 文件处理和模型训练模块
│   │   ├── core/        # ChatGLM微调核心代码
│   │   ├── tools/       # 数据处理工具
│   │   ├── models.py    # 数据模型
│   │   └── views.py     # API视图
│   ├── User/            # 用户认证模块
│   └── manage.py        # Django管理脚本
├── frontend/            # Vue3前端应用
│   ├── src/
│   │   ├── components/  # Vue组件
│   │   ├── router.ts    # 路由配置
│   │   └── main.ts      # 入口文件
│   └── package.json     # 依赖配置
└── docs/                # 项目文档
```

## 技术栈 | Tech Stack

### 后端 | Backend
- Django 4.0.2
- Django REST Framework
- ChatGLM-6B / ChatGLM2-6B
- DeepSpeed (模型训练)
- Transformers 4.33.0
- PyTorch

### 前端 | Frontend
- Vue 3.2
- TypeScript 4.5
- Element Plus 2.6
- Axios
- Vue Router 4.0

## 功能特性 | Features

### 1. 数据处理流程
- 上传SQLite数据库文件
- 自动提取和过滤数据
- 数据清洗和格式转换
- 训练集/验证集自动划分

### 2. 模型训练
- 支持多种微调方法：
  - Freeze (参数冻结)
  - P-Tuning / P-Tuning V2
  - LoRA (低秩适应)
  - 全参数微调
- 自动生成训练检查点
- 训练进度实时监控

### 3. 智能对话
- 基于微调模型的对话生成
- 上下文记忆功能
- 多轮对话支持
- 对话历史管理

### 4. 用户系统
- 用户注册和登录
- Token认证
- 用户数据隔离
- 权限管理

## 安装部署 | Installation

### 环境要求 | Requirements

- Python 3.8+
- Node.js 14+
- CUDA 11.0+ (GPU训练)
- 16GB+ RAM
- 20GB+ GPU显存 (推荐)

### 后端部署 | Backend Setup

1. 安装Python依赖

```bash
cd backend
pip install -r savefile/core/requirements.txt
```

2. 配置数据库

```bash
python manage.py makemigrations
python manage.py migrate
```

3. 创建超级用户

```bash
python manage.py createsuperuser
```

4. 下载ChatGLM模型

下载ChatGLM2-6B模型到 `savefile/core/work_need_dir/THUDM/chatglm2-6b-int4/`

5. 启动服务

```bash
python manage.py runserver 0.0.0.0:8000
```

### 前端部署 | Frontend Setup

1. 安装依赖

```bash
cd frontend
npm install
```

2. 配置API地址

修改 `src/` 中的API地址为后端服务地址

3. 开发模式运行

```bash
npm run serve
```

4. 生产环境构建

```bash
npm run build
```

## 使用说明 | Usage

### 1. 用户注册登录

访问前端页面，注册新用户账号并登录

### 2. 上传数据库文件

- 点击"文件上传"
- 选择SQLite数据库文件
- 系统自动解析并显示数据摘要

### 3. 数据处理和训练

- 选择数据区域和名称
- 点击"开始处理"
- 系统自动完成：
  - 数据提取和清洗
  - 训练集/验证集划分
  - 模型微调训练
- 获取训练密码用于后续对话

### 4. 智能对话

- 进入对话界面
- 输入问题进行对话
- 系统基于微调模型生成回复
- 支持多轮对话

## API接口 | API Endpoints

### 用户认证
- `POST /api/user/register/` - 用户注册
- `POST /api/user/login/` - 用户登录

### 文件处理
- `POST /api/savefile/upload/` - 上传数据库文件
- `POST /api/savefile/process/` - 处理数据并训练

### 对话
- `POST /api/savefile/predict/` - 对话生成

## 模型微调说明 | Fine-tuning Guide

本项目支持ChatGLM系列模型的多种微调方法，详细说明请参考 `backend/savefile/core/README.md`

支持的微调方法：
- Freeze方法：冻结部分参数，仅训练指定层
- P-Tuning方法：在Embedding层添加可训练参数
- LoRA方法：低秩矩阵分解，高效微调
- 全参数微调：使用DeepSpeed Zero-3

## 注意事项 | Notes

1. 模型文件较大，需要单独下载
2. GPU训练需要足够显存（推荐20GB+）
3. 首次训练时间较长，请耐心等待
4. 生产环境请修改Django的SECRET_KEY
5. 建议使用HTTPS部署

## 开发计划 | Roadmap

- [ ] 支持更多模型（LLaMA, Baichuan等）
- [ ] 增加模型评估功能
- [ ] 优化训练速度
- [ ] 添加数据可视化
- [ ] 支持分布式训练

## 许可证 | License

本项目仅用于学习和研究目的。

This project is for educational and research purposes only.

## 致谢 | Acknowledgments

- [ChatGLM-6B](https://github.com/THUDM/ChatGLM-6B)
- [ChatGLM2-6B](https://github.com/THUDM/ChatGLM2-6B)
- [ChatGLM-Finetuning](https://github.com/liucongg/ChatGLM-Finetuning)
