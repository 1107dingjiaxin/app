MVP 流程（基于 RTX 4070 8GB + 32GB 内存）
阶段目标：快速实现“少量人工标注 → 自动标注全量 → 人工复核”的闭环，验证精度与效率，并支撑后续扩展。
1. 环境与模型准备
核心框架：Python 3.10+，PyTorch（CUDA 11.8），Ultralytics YOLOv8。
基础模型：加载 yolov8m 或 yolov8l 预训练权重（4070 8GB 足以支撑微调和推理）。
辅助依赖：Albumentations（数据增强）、FastAPI（API 服务）、SQLite/JSON（元数据存储），前端可选 Electron + React 或纯 Web (Vite + React)。

2. 数据结构设计
存储规划：
原始图片目录 images/
用户手工标注示例 annotations/manual/（YOLO txt）
自动标注产出 annotations/auto/
数据登记 dataset_meta.db（含图片状态、类别、置信度阈值等）
类别配置：classes.yaml 存 20 个类别，确保标注界面与训练脚本共用。
3. 用户标注模块（交互界面 + 服务）
流程：
前端列出所有待标注图片；用户为每个类别选 10 张左右样本，框定目标并保存。
后端将标注写入 annotations/manual/，并更新数据库：记录样本数量、是否满足触发训练条件。
交互要点：支持矩形框操作、类别选择、快捷键、Zoom/Tilt；实时展示当前类别已标注数量。
4. 轻量训练 / 增量适配
触发条件：累计 ≥ 每类 10 个框时，后台开启一次快速微调。
策略：
采用 YOLOv8 微调，冻结前几层，使用 5~10 epoch，batch size 8（4070 8GB 可应付）。
如内存/显存紧张，可切换到 yolov8s 或加入梯度累积。
训练完成后导出最优权重 weights/custom_best.pt。
时间预估：约 10~20 分钟（取决于样本数量和增强策略）。
5. 自动标注任务
推理服务：加载最新权重，对未标注图片批量推理，输出 YOLO txt 到 annotations/auto/。
标签过滤：允许设置置信度阈值与 NMS IoU；记录每张图的自动标注置信度统计，用于界面展示。
任务管理：支持分批处理、可暂停/恢复；处理进度、GPU 占用实时显示。
6. 人工复核与修订
复核界面：用户浏览自动标注结果，可拖动置信度滑条筛选低置信样例，直接修正/删除框。
同步更新：保存修改后写回 annotations/auto/（并标记为“人工确认”），同时追加到下次训练集（实现迭代提升）。
7. 导出和集成
数据导出：一键将 images/ + annotations/(manual+final) 打包为 YOLO 数据集结构，可自定义 train/val/test 划分。
接口开放：
REST API：/annotate, /status, /export 等，第三方可调用。
可选提供 CLI：cli annotate --weights ... --images ...。
预留 SDK 封装（Python 包），便于集成至其它流程。
8. 性能与监控
系统资源：留意 4070 显存；训练/推理时锁定显存上限；与界面进程分离，避免阻塞。
日志与监控：FastAPI + uvicorn 内置日志；训练推理过程输出至 logs/；界面展示耗时、准确率、GPU 使用率。
9. MVP 验证指标
准确率：对抽样复核图片对比人工标注，目标 Box IoU ≥ 0.5 正确率达到预设阈值（如 80%）。
效率提升：记录人工仅标注 200 个框 vs 自动完成 1000 张图片的时间对比。
用户体验：根据内部测试或早期用户反馈完善交互（例如标注工具流畅度、批量操作支持）。
10. 后续迭代方向（MVP 之后）
更多模型适配（GroundingDINO 融合、半监督策略）
主动学习：自动推荐最有价值的样本给用户标注
协作模式：多人标注、权限管理
更丰富的数据导出格式（COCO、LabelMe 等）
按以上流程，可在现有硬件上构建出一个可靠的智能标注 MVP，快速验证方案可行性，并为后续扩展功能打下基础。

## 实际操作指引

### 后端服务
- 激活环境：`conda activate yolo-annotator`
- 启动 API：`uvicorn backend.app.main:app --reload`
- 健康检查：访问 `http://127.0.0.1:8000/health`

### 前端界面
- 安装依赖：在 `frontend/` 目录执行 `npm install`
- 本地开发：运行 `npm run dev`，浏览器访问 `http://127.0.0.1:5173`

### 常用脚本
```
# 批量注册图片（默认扫描 backend/data/images）
python scripts/register_images.py

# 触发训练（需要已有 status=manual 的图片与 txt 标注）
python scripts/run_training.py

# 对未自动标注的图片执行推理（可选 --limit 控制数量）
python scripts/auto_annotate.py --limit 100
```

### REST API 摘要
- `GET /api/v1/images`：获取图片列表
- `POST /api/v1/images`：注册图片元数据
- `PATCH /api/v1/images/{id}/status`：更新图片状态与置信度
- `POST /api/v1/annotations/manual`：保存人工标注（YOLO txt）
- `POST /api/v1/annotations/auto`：对待处理图片执行自动标注
- `POST /api/v1/training/run`：基于人工标注启动 YOLO 微调

接口响应均为 JSON，可在前端或脚本中直接调用。当前版本训练与推理为同步执行，建议在 GPU 环境运行，后续可引入后台任务与进度查询功能。