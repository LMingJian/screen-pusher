# 备注

对于 Linux 系统，因为 Linux 万物都是设备的特性，因此并不需要像 Windows 一样下载一堆依赖，也不用变成，可以直接使用 Shell 脚本。

对于 Linux，只需要确保系统存在 ffmpeg 和 mediamtx 服务即可。

另外，一般只需下载 mediamtx，ffmpeg 大部分 Linux 发行版自带。

在使用 ffmpeg 推流时，可以通过 `-f x11grab` 指定 X11 来抓取屏幕，通过 `-i :0.0` 来指定输入源为屏幕画面。

详细的指令为：`ffmpeg -f x11grab -i :0.0 -vcodec libx264 ..... -rtsp_transport tcp -f rtsp rtsp://localhost:8554/desktop`
