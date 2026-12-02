# Screen-Pusher 屏幕画面推流

# 概述

这个产品用于获取电脑屏幕画面，然后推流到本地 RTSP 服务器，最终实现可以通过 RTSP 拉取电脑屏幕的需求。

特别的，通过修改 RTSP 服务器的配置，还可以通过 RTMP，HLS 等方式进行拉流。

# 依赖

**注意，对于 Windows 系统，必须安装以下的依赖。**

- [ rdp/screen-capture-recorder-to-video-windows-free ](https://github.com/rdp/screen-capture-recorder-to-video-windows-free)：在 Windows 中，因为没有专门的设备来捕获屏幕，因此需要通过该项目的软件 `Setup.Screen.Capturer.Recorder.v0.13.3.exe` 来生成一个捕获电脑画面的虚拟视频设备和虚拟音频设备。生成的设备名是 `screen-capture-recorder` 和 `virtual-audio-capturer`。
- [ bluenviron/mediamtx ](https://github.com/bluenviron/mediamtx)：通过在电脑本机后台运行音视频服务器 mediamtx，来实现 RTSP，RTMP，HLS 等视频转码功能（注意将 mediamtx 放入系统环境变量）。
- [ FFmpeg ](https://ffmpeg.org/)：安装 ffmpeg 实现屏幕捕获然后转码推流的作用（注意将 ffmpeg 放入系统环境变量）。

另外，以下依赖是可选项，当捕获屏幕不是 1920*1080 分辨率时，应当下载以下依赖，并对 `Screen.Capturer.Recorder` 进行配置。

- [ Java 8 ](https://www.java.com/zh-CN/)：上述软件如果需要配置捕获分辨率，帧率，缩放等，则需要 Java 8 环境。

# 开机自启

~~对于 Windows 系统，前往 `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp` 添加程序 `ScreenPusher.exe` 的快捷方式来实现开机自启动。~~

已通过 Inno Setup 打包时写入注册表自启。

# RTSP 地址

默认的取流地址：`rtsp://电脑自身IP:8554/desktop`

# 示例

该软件为系统托盘软件，没有主要的可视化控制界面，足够隐藏以及安静。

![img_0.png](resource/img_0.png)

![img_1.png](resource/img_1.png)

![img_2.png](resource/img_2.png)

# 特别的

可以通过编写 `ffmpeg.txt`（位于 `%LOCALAPPDATA%\ScreenPusher`）来自定义 ffmpeg 推流参数，txt 文件的参数格式如下：

```angular2html
-f dshow
-i video="screen-capture-recorder"
-vcodec libx264
-preset fast
-tune zerolatency
-b:v 2000k
-maxrate 3000k
-bufsize 6000k
-rtsp_transport tcp
-pix_fmt yuv420p
-f rtsp rtsp://localhost:8554/desktop
```

如需推送音频，请在 `ffmpeg.txt` 写入：

```angular2html
-f dshow
-i video="screen-capture-recorder"
-f dshow
-i audio="virtual-audio-capturer"
-vcodec libx264
-preset fast
-tune zerolatency
-pix_fmt yuv420p
-b:v 2000k
-maxrate 3000k
-bufsize 6000k
-acodec aac
-b:a 128k
-rtsp_transport tcp
-f rtsp rtsp://localhost:8554/desktop
```

# 打包

首先通过 pyinstaller 打包为可执行文件。

```powershell
pyinstaller --onefile --windowed --clean `
  --name=ScreenPusher `
  --icon=resource/live.ico `
  --version-file=file_version_info.txt `
  main.py
```

接着通过 Inno Setup 将应用和依赖一起打包。

```powershell
& "D:\Program Files\Inno Setup 7\ISCC.exe" setup.iss
```
