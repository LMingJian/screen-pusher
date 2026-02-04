#!/bin/bash

# 定义文件路径
FFMPEG_LOG="./ffmpeg.log"
FFMPEG_PID="./ffmpeg.pid"

MEDIAMTX_LOG="./mediamtx.log"
MEDIAMTX_PID="./mediamtx.pid"
MEDIAMTX_CONFIG="./mediamtx.yml"

# 启动 MediaMTX 服务器
echo "正在启动 MediaMTX 服务器..."
./mediamtx "$MEDIAMTX_CONFIG" > "$MEDIAMTX_LOG" 2>&1 &
MEDIAMTX_PROCESS_ID=$!
echo $MEDIAMTX_PROCESS_ID > "$MEDIAMTX_PID"
sleep 2

# 验证 MediaMTX 是否成功启动
if kill -0 $MEDIAMTX_PROCESS_ID 2>/dev/null; then
    echo "✓ MediaMTX 服务器已启动 PID: $MEDIAMTX_PROCESS_ID"
else
    echo "✗ MediaMTX 服务器启动失败，请检查日志: $MEDIAMTX_LOG"
    exit 1
fi

# 启动 FFmpeg 推流
echo "正在启动 FFmpeg 推流..."
ffmpeg -f x11grab -i :0.0 -vcodec libx264 -preset fast -tune zerolatency -pix_fmt yuv420p -b:v 2000k -maxrate 3000k -bufsize 6000k -rtsp_transport tcp -f rtsp rtsp://localhost:8554/desktop > "$FFMPEG_LOG" 2>&1 &
FFMPEG_PROCESS_ID=$!
echo $FFMPEG_PROCESS_ID > "$FFMPEG_PID"

# 验证 FFmpeg 是否成功启动
sleep 2
if kill -0 $FFMPEG_PROCESS_ID 2>/dev/null; then
    echo "✓ FFmpeg 推流已启动 PID: $FFMPEG_PROCESS_ID"
else
    echo "✗ FFmpeg 推流启动失败，请检查日志: $FFMPEG_LOG"
    # 停止已启动的服务
    kill $(cat "$MEDIAMTX_PID") 2>/dev/null
    exit 1
fi

echo ""
echo "=== 所有服务已成功启动 ==="
echo "MediaMTX PID: $MEDIAMTX_PROCESS_ID | 日志: $MEDIAMTX_LOG"
echo "FFmpeg PID: $FFMPEG_PROCESS_ID | 日志: $FFMPEG_LOG"
echo ""
echo "查看日志:"
echo "  tail -f $MEDIAMTX_LOG"
echo "  tail -f $FFMPEG_LOG"
echo ""
echo "停止服务:"
echo "  sudo ./stop_screenpush.sh"
