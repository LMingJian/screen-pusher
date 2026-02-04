#!/bin/bash

# 定义 PID 文件路径
FFMPEG_PID="./ffmpeg.pid"
MEDIAMTX_PID="./mediamtx.pid"

echo "正在停止服务..."

# 停止FFmpeg进程
if [ -f "$FFMPEG_PID" ]; then
    FFMPEG_PID_NUM=$(cat "$FFMPEG_PID")
    if kill -0 $FFMPEG_PID_NUM 2>/dev/null; then
        kill $FFMPEG_PID_NUM
        echo "✓ FFmpeg 进程(PID: $FFMPEG_PID_NUM)已停止"
    else
        echo "- FFmpeg 进程(PID: $FFMPEG_PID_NUM)未运行"
    fi
    rm -f "$FFMPEG_PID"
fi

# 停止 MediaMTX 进程
if [ -f "$MEDIAMTX_PID" ]; then
    MEDIAMTX_PID_NUM=$(cat "$MEDIAMTX_PID")
    if kill -0 $MEDIAMTX_PID_NUM 2>/dev/null; then
        kill $MEDIAMTX_PID_NUM
        echo "✓ MediaMTX 进程(PID: $MEDIAMTX_PID_NUM)已停止"
    else
        echo "- MediaMTX 进程(PID: $MEDIAMTX_PID_NUM)未运行"
    fi
    rm -f "$MEDIAMTX_PID"
fi

echo "服务停止完成"
