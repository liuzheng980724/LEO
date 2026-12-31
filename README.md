# LEO · 学生会值班室

在这台 Mac 上双击 `start.command`，终端出现启动地址后打开 [尾鳥たん](http://127.0.0.1:8199/leo)。已经运行时直接打开网页即可。终端按 Ctrl+C 停止该次启动的服务。项目复用 Comfy Desktop 的 Python 环境，在 8199 端口单独运行，默认使用本地 Ollama 的 gemma4:26b。

## 首次安装（macOS）

先安装 ComfyUI Desktop、Node.js、uv 和 Ollama。默认 ComfyUI 安装根目录为 `~/ComfyUI-Installs/ComfyUI`，路径不同可设置 `COMFY_HOME`。在仓库根目录运行以下命令。

```sh
npm ci
./setup-voice.command
ollama pull gemma4:26b
./start.command
```

文字对话和朗读可直接使用仓库内的三维角色与教室背景。麦克风输入还需按下文安装 Whisper。重新生成角色请参考 [三维工程说明](Tan-README.md)。模型权重、录音、运行历史和打包文件均不随仓库分发。

## 使用

输入问题或点「录音」，说完点「停止并发送」。录音上限约 29 秒，需要浏览器麦克风权限。展开「角色偏好与本地模型」可调整语气，例如“称呼我为会长，每次只建议一件事”。模型读取最近三轮对话。刷新重置网页对话，ComfyUI 的任务历史仍可能保留原文、录音和合成音频。请勿向公网开放服务。

联网默认关闭。开启后会把本轮完整问题发给中文维基百科，适合输入关键词。若本机已有支持 JSON 的 SearXNG，可用 `LEO_SEARXNG=http://127.0.0.1:8080 ./start.command` 启动。此选项尚未实测。

## 在 ComfyUI 中检查

将 LEO.json 拖入 [本项目的画布](http://127.0.0.1:8199/)。默认桌面实例没有加载本项目节点。画布运行可检查五个节点，播放请从尾鳥たん网页提交，网页使用 custom_nodes/leo/workflow.api.json 并按任务 ID 取回结果。

1. LEOListen 接收文字或 16 kHz 单声道 WAV，后者交由本机 whisper-cli 转写。
2. LEOSearch 只在开启检索时访问网络。
3. LEOAnswer 通过 Ollama 生成回答和动作编号。
4. LEOPerform 默认使用本地 Kokoro v1.1 轻柔音色，可切换清亮或 macOS Tingting 系统原声。换机时先安装 uv 并运行 `./setup-voice.command`。助理页可调整语速并试听，设置保存在当前浏览器。浏览器逐帧绘制三维角色，以音量驱动口型。

运行 `python3 verify.py` 测文字，`python3 verify.py 文件.wav` 测录音，`python3 verify.py --search` 测联网。语音权重保存在 .runtime/ggml-base.bin，未纳入 Git。换机时需要安装 whisper.cpp 并从 [Whisper 模型库](https://huggingface.co/ggerganov/whisper.cpp/blob/main/ggml-base.bin) 下载此文件，按需设置 COMFY_HOME。

## 验证范围

实时渲染和整轮问答分开运行。当前使用预设动作、音量口型和提示词，不包含权重训练、逐帧视频扩散、日历访问或长期记忆。Luna-MinimaxH3 是 MiniMax H3 的节点包，尚未选定视频模型。后续测试可分别记录首句延迟、播放帧率、音画偏差与峰值内存。

## 尾鳥たん · 运动外套版

助理页面、下载链接与 LEO.json 中的 Preview3D 均使用 Tan-fitted.glb。启动时 start.command 将此文件复制到 .runtime/out，并在工作流目录中首次创建 LEO-Tan.json。网页通过 Three.js 加载贴图和网格，重组头部与发束，用局部着色器表现眨眼和语音口型。导出的模型仍为静态网格。原先的 Tan.glb、tan.mjs 和 export.mjs 仅供旧版参考。

在项目目录执行 npm ci 可恢复网页依赖。双击 start.command 启动服务。重新建模参见 Tan-README.md，替换根目录的 Tan-fitted.glb 后重新启动即可更新助理。

## 日式教室背景

助理页默认加载 backgrounds/LEO-classroom-spring.png。在「背景、角色偏好与本地模型」中可切换到夏日窗光，选择会保存在本机浏览器。启动脚本会把图片放入 .runtime/input。教室采用静态背景，三维角色单独实时绘制，全身时按过道位置调整构图。

在 8200 端口的工作流列表中打开 Classroom 或 Classroom-spring。生成使用本地 Counterfeit-V3.0_fix_fp16.safetensors，权重位于 .runtime/models/checkpoints，分辨率为 896 × 576。两个工作流的种子分别是 3941805 和 735487。也可在工程根目录运行 python3 run_graph.py Classroom 或 python3 run_graph.py Classroom-spring。输出位于 .runtime/studio/out，不会自动覆盖当前背景。
