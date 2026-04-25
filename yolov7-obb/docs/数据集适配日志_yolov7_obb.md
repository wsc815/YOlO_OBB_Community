# YOLOv7-OBB 数据集适配日志（train.txt / val.txt）

本文记录把现有 YOLOv8/11 OBB 数据集适配为本仓库 `yolov7-obb` 训练格式的完整可复现流程。

## 1. 前置条件

- 项目路径：
  - `/home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb`
- 数据集路径：
  - `/home/ubuntu/wsc_workspace/wsc_datasets/obb_4vegtables_3weeds_1024x768_4988_701515`
- 环境：
  - `conda` 环境名：`yolov5`

## 2. 为什么要转换

`yolov7-obb` 的 dataloader 读取的是“每行一个图片 + 多个框”的文本格式：

- 每行结构：
  - `image_path x1,y1,x2,y2,x3,y3,x4,y4,class_name ...`
- 坐标要求：
  - 绝对像素坐标（不是 0~1 归一化）

而当前数据集标签是 YOLO OBB 常见格式：

- 每行结构：
  - `class_id x1 y1 x2 y2 x3 y3 x4 y4`
- 坐标：
  - 0~1 归一化

因此需要做一次格式转换。

## 3. 转换工具脚本

脚本路径：

- `tools/convert_v8obb_to_y7txt.py`

功能：

- 读取 `data.yaml` 的 `names`
- 遍历 `images/train`、`images/val`
- 跳过非 PIL 可读图片（例如 `.npy`）
- 把标签里的归一化 OBB 坐标转换为像素坐标
- 输出：
  - `train.txt`
  - `val.txt`
  - `model_data/obb_7classes.txt`

## 4. 执行转换（可直接复制）

```bash
cd /home/ubuntu/wsc_workspace

conda run -n yolov5 python \
  /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/tools/convert_v8obb_to_y7txt.py \
  --data-root /home/ubuntu/wsc_workspace/wsc_datasets/obb_4vegtables_3weeds_1024x768_4988_701515 \
  --data-yaml /home/ubuntu/wsc_workspace/wsc_datasets/obb_4vegtables_3weeds_1024x768_4988_701515/data.yaml \
  --out-train /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/train.txt \
  --out-val /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/val.txt \
  --out-classes /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/model_data/obb_7classes.txt
```

本次执行结果（参考）：

- train: `written=3481`
- val: `written=747`
- 原因说明：数据目录中有少量 `.npy` 文件，不是标准图片，已自动跳过。

## 5. 快速校验

```bash
wc -l \
  /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/train.txt \
  /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/val.txt

head -n 2 /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/train.txt
```

检查点：

- 行数与预期一致（本次 3481/747）
- 每行第 1 列为图片绝对路径
- 后续每个框是 `8个坐标+类别名` 的逗号分隔格式

## 6. train.py 对应配置

文件：

- `train.py`

确认以下字段：

```python
classes_path = 'model_data/obb_7classes.txt'
save_dir = '/home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/runs/obb'
train_annotation_path = '/home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/train.txt'
val_annotation_path = '/home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/val.txt'
```

## 7. 常见错误与处理

1. `FileNotFoundError: ... train.txt`
- 原因：转换脚本未执行或输出路径不对。
- 处理：重新运行第 4 节命令。

2. `cannot identify image file` 或读取异常
- 原因：txt 中混入 `.npy` 或坏图。
- 处理：确保只写入标准图片后缀（本脚本已自动过滤）。

3. `KeyError/IndexError` 类别错误
- 原因：`data.yaml` 的 `names` 与标签类 id 不匹配。
- 处理：检查 `data.yaml` 的类别顺序和数量。

## 8. 复现实验最小步骤（摘要）

```bash
# 1) 生成 train/val txt
conda run -n yolov5 python tools/convert_v8obb_to_y7txt.py ...

# 2) 检查 train.py 中 classes_path/train_annotation_path/val_annotation_path

# 3) 进入项目并启动训练
cd /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb
conda run -n yolov5 python train.py
```

