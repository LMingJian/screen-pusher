import subprocess
import os
import sys
import time
import shlex

import pystray
from PIL import Image
import threading
import logging

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMessageBox, QApplication

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

APP_DATA_DIR = os.path.join(os.environ['LOCALAPPDATA'], 'ScreenPusher')
os.makedirs(APP_DATA_DIR, exist_ok=True)
LOG_FILE = os.path.join(APP_DATA_DIR, 'screen-pusher.log')
FFMPEG_LOG = os.path.join(APP_DATA_DIR, 'ffmpeg.log')
FFMPEG_CONF = os.path.join(APP_DATA_DIR, 'ffmpeg.txt')

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, encoding='utf-8', mode='a')],
)

class MediaStreamer:

    def __init__(self):
        self.mediamtx_process = None
        self.ffmpeg_process = None
        self.tray_icon = None

        self.ffmpeg_exe = os.path.join(BASE_DIR, 'library', 'ffmpeg', 'bin', 'ffmpeg.exe')
        self.mediamtx_exe = os.path.join(BASE_DIR, 'library', 'mediamtx', 'mediamtx.exe')
        self.mediamtx_conf = os.path.join(BASE_DIR, 'library', 'mediamtx', 'mediamtx.yml')
        self.icon_path = os.path.join(BASE_DIR, 'resource', 'live.ico')

    def create_tray_icon(self):
        """创建系统托盘图标"""
        image = Image.open(self.icon_path)
        menu = pystray.Menu(
            pystray.MenuItem('启动推流', self.start_stream),
            pystray.MenuItem('停止推流', self.stop_stream),
            pystray.MenuItem('退出', self.exit_app)
        )
        self.tray_icon = pystray.Icon("ScreenPusher", image, "桌面推流服务", menu)

    def check_environment(self):
        """检查命令处理文件"""
        # 检查 ffmpeg.exe 是否在文件夹内
        try:
            subprocess.run([self.ffmpeg_exe, "-version"],
                           check=True,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        except Exception as e:
            self.show_message(str(e),
                              '请到 https://www.gyan.dev/ffmpeg/builds 下载 Windows 系统下的 FFmpeg 执行文件。\n'
                              '请将执行文件放置在软件文件夹内。\n'
                              f'请确保路径： {self.ffmpeg_exe} 存在。\n',
                              )
        # 检查 mediamtx.exe 是否在文件夹内
        try:
            subprocess.run([self.mediamtx_exe, "--version"],
                           check=True,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        except Exception as e:
            self.show_message(str(e),
                              '请到 https://github.com/bluenviron/mediamtx 下载 Windows 系统下的 mediamtx 可执行文件。\n'
                              '请将执行文件放置在软件文件夹内。\n'
                              f'请确保路径： {self.mediamtx_exe} 存在。\n'
                              f'请确保路径： {self.mediamtx_conf} 存在。\n'
                              )
        # 检查虚拟设备是否存在
        try:
            # subprocess 模块不允许任何空白字符出现在它的参数，即不能使用 “-list_devices true -f dshow -i dummy”，必须分开
            result = subprocess.run([self.ffmpeg_exe, "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
                           check=True,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE,
                           creationflags=subprocess.CREATE_NO_WINDOW)
            # 上述 ffmpeg 命令执行后必定错误，因此需要捕获错误输出。
            stdout_output = result.stderr.decode('utf-8')  # 解码为字符串
            # print(stdout_output)
            if 'screen-capture-recorder' not in stdout_output:
                self.show_message('No Virtual Device',
                                  '请从 https://github.com/rdp/screen-capture-recorder-to-video-windows-free 下载并安装虚拟设备。\n'
                                  'Setup.Screen.Capturer.Recorder.v0.13.3.exe\n'
                                  )
        except Exception as e:
            self.show_message(str(e), '请检查 ffmpeg 执行路径！')

        return 0

    def show_message(self, text: str, detailed: str):
        msg = QMessageBox()
        icon = QIcon(self.icon_path)
        msg.setWindowIcon(icon)
        msg.setWindowTitle("Warning")
        msg.setIcon(QMessageBox.Warning)  # noqa
        msg.setText(text)
        msg.setDetailedText(detailed)
        msg.exec()
        sys.exit(0)

    def start_mediamtx(self):
        mediamtx_cmd = [self.mediamtx_exe, self.mediamtx_conf]
        if self.mediamtx_process and self.mediamtx_process.poll() is None:
            logging.info("MediaMTX is already running, skip.")
            return
        try:
            self.mediamtx_process = subprocess.Popen(
                mediamtx_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            logging.info(f"mediamtx Start：{self.mediamtx_process.pid}")
            time.sleep(2)
            # 检查是否成功启动
            ret_code = self.mediamtx_process.poll()
            if ret_code is not None and ret_code != 0:
                _, stderr = self.mediamtx_process.communicate()
                if stderr:
                    error_msg = stderr.decode('utf-8', errors='replace').strip()
                else:
                    error_msg = (f"MediaMTX 启动失败，退出码：{ret_code}。"
                                 f"请检查端口 8554 是否被占用，以及配置文件路径是否正确。")
                self.show_message(error_msg, 'None')
                raise RuntimeError(error_msg)
        except Exception as e:
            logging.info(f"Error: {str(e)}")
            self.show_message(str(e), 'None')
            raise RuntimeError(e)

    def start_ffmpeg(self):
        """启动推流服务"""
        if os.path.exists(FFMPEG_CONF):
            with open(FFMPEG_CONF, 'r', encoding='utf-8') as f:
                ffmpeg_data = ' '.join([item.strip() for item in f.readlines()])
            ffmpeg_cmd = [self.ffmpeg_exe] + shlex.split(ffmpeg_data)
        else:
            ffmpeg_cmd = [
                self.ffmpeg_exe,
                '-f', 'dshow',
                '-i', 'video=screen-capture-recorder',
                '-vcodec', 'libx264',
                '-preset', 'fast',
                '-tune', 'zerolatency',
                '-pix_fmt', 'yuv420p',
                '-b:v', '2000k',
                '-maxrate', '3000k',
                '-bufsize', '6000k',
                '-rtsp_transport', 'tcp',
                '-f', 'rtsp',
                'rtsp://localhost:8554/desktop',
            ]
        try:
            with open(FFMPEG_LOG, 'w') as log_file:
                self.ffmpeg_process = subprocess.Popen(
                    ffmpeg_cmd,
                    stdout=log_file,
                    stderr=log_file,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            logging.info(f"ffmpeg Start：{self.ffmpeg_process.pid}")
            time.sleep(2)
            ret_code = self.ffmpeg_process.poll()
            if ret_code is not None and ret_code != 0:
                _, stderr = self.ffmpeg_process.communicate()
                error_msg = stderr.decode('utf-8') if stderr else "Unknown error occurred"
                self.show_message(str(error_msg), 'None')
                raise RuntimeError(error_msg)
        except Exception as e:
            logging.info(f"Error: {str(e)}")
            self.show_message(str(e), 'None')
            raise RuntimeError(e)

    def stop_stream(self):
        """停止推流服务"""
        self.stop_ffmpeg()
        time.sleep(2)
        self.stop_mediamtx()
        logging.info("Finish Stop")

    def stop_ffmpeg(self):
        if self.ffmpeg_process and self.ffmpeg_process.poll() is None:
            try:
                self.ffmpeg_process.terminate()
                self.ffmpeg_process.wait(timeout=5)
                logging.info("FFmpeg stopped gracefully.")
            except subprocess.TimeoutExpired:
                self.ffmpeg_process.kill()
                logging.warning("Force killed FFmpeg after timeout.")
            finally:
                self.ffmpeg_process = None

    def stop_mediamtx(self):
        if self.mediamtx_process and self.mediamtx_process.poll() is None:
            try:
                self.mediamtx_process.terminate()
                self.mediamtx_process.wait(timeout=5)
                logging.info("MediaMTX stopped gracefully.")
            except subprocess.TimeoutExpired:
                self.mediamtx_process.kill()
                logging.warning("Force killed MediaMTX after timeout.")
            finally:
                self.mediamtx_process = None

    def start_stream(self):
        if self.ffmpeg_process and self.ffmpeg_process.poll() is None:
            pass
        if self.mediamtx_process and self.mediamtx_process.poll() is None:
            pass
        self.start_mediamtx()
        time.sleep(2)
        self.start_ffmpeg()

    def exit_app(self):
        """退出应用程序"""
        self.stop_stream()
        self.tray_icon.stop()

    def run(self):
        """主运行方法"""
        self.create_tray_icon()
        threading.Thread(target=self.start_mediamtx, daemon=True).start()
        threading.Thread(target=self.start_ffmpeg, daemon=True).start()
        self.tray_icon.run()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    streamer = MediaStreamer()
    streamer.check_environment()
    streamer.run()

