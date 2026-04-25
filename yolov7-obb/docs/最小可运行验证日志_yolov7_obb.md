# YOLOv7-OBB 最小可运行验证日志（yolov5 conda 环境）

目标：在已有 `conda` 环境 `yolov5` 中验证 `yolov7-obb` 是否可最小运行。

仓库路径：
`/home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb`

环境路径：
`/home/ubuntu/miniconda3/envs/yolov5`

## 1. 验证范围

本次最小验证包含：
1. `nms_rotated` 扩展编译（先 GPU 尝试，再 CPU 兜底）。
2. 扩展导入测试。
3. `YoloBody` 模型构建与随机输入前向测试。

不包含：
- 真实数据集训练（`train.py` 全流程）
- mAP 评估

## 2. 预检查

```bash
ls -la /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb
```

观察到：
- 仓库包含 `train.py`、`utils/nms_rotated/setup.py`。
- 仅有 Windows 预编译文件：`nms_rotated_ext.cp38-win_amd64.pyd`。
- Linux 下需要自行编译 `.so`。

## 3. 第一次尝试：GPU 扩展编译（失败）

执行命令：

```bash
conda run -n yolov5 bash -lc '
set -e
cd /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/utils/nms_rotated
rm -rf build *.so
export CUDA_HOME=/home/ubuntu/miniconda3/envs/yolov5
export PATH="$CUDA_HOME/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_HOME/lib:$CUDA_HOME/targets/x86_64-linux/lib:${LD_LIBRARY_PATH:-}"
export LIBRARY_PATH="$CUDA_HOME/lib:$CUDA_HOME/targets/x86_64-linux/lib:${LIBRARY_PATH:-}"
export CPATH="$CUDA_HOME/include:$CUDA_HOME/targets/x86_64-linux/include:${CPATH:-}"
export CPLUS_INCLUDE_PATH="$CUDA_HOME/include:$CUDA_HOME/targets/x86_64-linux/include:${CPLUS_INCLUDE_PATH:-}"
FORCE_CUDA=1 python setup.py build_ext --inplace
'
```

失败报错（关键）：
- `src/poly_nms_cuda.cu:4:10: fatal error: THC/THC.h: No such file or directory`

结论：
- 该仓库的 CUDA 代码使用了旧版 `THC/THC.h` 接口。
- 在当前 `torch==1.12.0` 环境下无法直接完成 CUDA 版扩展编译。

## 4. 第二次尝试：CPU 扩展编译（成功）

执行命令：

```bash
conda run -n yolov5 bash -lc '
set -e
cd /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb/utils/nms_rotated
rm -rf build *.so
FORCE_CUDA=0 CUDA_VISIBLE_DEVICES=-1 python setup.py build_ext --inplace
'
```

结果：
- `nms_rotated_ext.cpython-38-x86_64-linux-gnu.so` 编译成功。

## 5. 导入与前向冒烟测试

执行命令：

```bash
conda run -n yolov5 bash -lc '
cd /home/ubuntu/wsc_workspace/wsc_code/ultralytics_light4jetson/yolo_obb_community/yolov7-obb
python - <<"PY"
import torch
from utils.nms_rotated import nms_rotated_ext
from nets.yolo import YoloBody
print("torch", torch.__version__, "cuda", torch.version.cuda, "cuda_available", torch.cuda.is_available())
print("nms_rotated_ext loaded:", nms_rotated_ext is not None)
model = YoloBody(anchors_mask=[[6,7,8],[3,4,5],[0,1,2]], num_classes=7, phi="l", pretrained=False).eval()
with torch.no_grad():
    x = torch.randn(1, 3, 128, 128)
    y = model(x)
print("forward ok, outputs:", len(y), [tuple(t.shape) for t in y])
PY
'
```

输出：
- `torch 1.12.0+cu116 cuda 11.6 cuda_available True`
- `nms_rotated_ext loaded: True`
- `forward ok, outputs: 3 [(1, 39, 4, 4), (1, 39, 8, 8), (1, 39, 16, 16)]`

## 6. 最小验证结论

- `yolov7-obb` 在 `yolov5` 环境中 **可以完成最小可运行验证**（CPU 扩展 + 模型前向通过）。
- 当前环境下 **CUDA 版 nms 扩展不可直接编译**，根因是 `THC/THC.h` 旧接口与 `torch 1.12` 不兼容。

## 7. 下一步建议

1. 若目标是快速跑通训练：
   - 先按当前状态继续（CPU nms 扩展）进行短程训练验证。

2. 若目标是完整 CUDA 版复现：
   - 方案A：降级到与该仓库更匹配的旧版 `torch` 栈（需重新建环境）。
   - 方案B：修改 `poly_nms_cuda.cu` 以兼容新 `torch`（代码适配工作量较大）。

