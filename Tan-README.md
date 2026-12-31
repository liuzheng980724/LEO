# 尾鳥たん · 三视图重建

用浏览器打开 Tan-viewer.html 可离线对照。左边是透明三视图，右边是 Tan-fitted.glb 实际网格。切换「白模」可关闭投影贴图，拖动右半边可观察斜侧面。Tan-comparison.png 每组左为原图、右为模型，依次为正面、侧面和背面。

## 重建工作流

本机双击 studio.command 后访问 http://127.0.0.1:8200/ ，从工作流列表打开下列文件。使用其他 ComfyUI 实例时，复制 custom_nodes/tan_rebuild 至 custom_nodes 并重启，输入目录放入 Tan-transparent.png。需要 NumPy、SciPy、Pillow 和 PyTorch。本机的 ComfyUI 环境已经满足要求。

- Tan-Fit.json 使用项目自定义节点，根据这张图的对应位置、透明通道和各部位横截面生成分件网格，烘焙原图纹理，输出 Tan-fitted.glb、三面渲染和对照图。此节点按这张 1536 × 1024 的三视图标定，适用于本次角色。参数可在 custom_nodes/tan_rebuild/fit.py 的 part 调用中修改，改完重启建模实例。重新运行会更新 .runtime/studio/out 内的同名文件。此流程独立于扩散模型。
- Tan-Hunyuan.json 使用同一张图，节点按透明边界拆分正、侧、背三个输入，通过 Hunyuan3D 2 MV Turbo 生成无贴图网格。固定种子 240731，8 步，CFG 4，潜空间分辨率 2048，体素分辨率 144。此次输出另存为 Tan-Hunyuan.glb。权重文件存于本机 .runtime/models/checkpoints/hunyuan3d-dit-v2-mv-turbo_fp16.safetensors。迁移时可从 [Comfy-Org](https://huggingface.co/Comfy-Org/Hunyuan-3D-2.0/blob/main/split_files/hunyuan3d-dit-v2-mv-turbo_fp16.safetensors) 获取，核对 SHA-256 为 172d7a989b99f66af760da0080d8c6f6350c72609536cf0c55b87a4afa574e45。工程包未包含权重。

API 工作流保存在 workflows 目录。建模实例启动后从工程目录执行 python3 run_graph.py Tan-Fit 或 python3 run_graph.py Tan-Hunyuan。若要更新离线浏览器对照页，复制新生成的 Tan-fitted.glb 到根目录，执行 npm ci 和 python3 workflows/build_viewer.py。

## 适用范围

Tan-metrics.json 记录各角度正交渲染轮廓与参考图 alpha 大于 127 的像素区域之交并比。数值不代表五官、贴图或隐藏面还原程度。背后遮挡处、另一侧、手指和服装纵深按可见轮廓推定。眼睛与嘴部主要依赖纹理，侧脸和发梢仍有形状差异。两种 GLB 均为静态资产，尚未绑定骨骼。既有 8199 问答原型保留不变。
