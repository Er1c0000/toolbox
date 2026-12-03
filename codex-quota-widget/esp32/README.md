# ESP32-S3 Codex 与 Gemini 额度显示

双击 `启动Wi-Fi同步.cmd` 后，电脑每 60 秒读取 Codex 与 Antigravity 的 Gemini 模型组额度。屏幕同时显示两组 5 小时和周剩余百分比、重置时间，并分别标记查询失败或更新中断的旧读数。

电脑和开发板在同一局域网时，脚本优先使用 Wi-Fi，连不上时改用低功耗蓝牙。也可以使用 `启动蓝牙同步.cmd` 或 `启动开发板同步.cmd` 分别经蓝牙或 USB 串口发送。串口可用 `启动开发板同步.cmd --port COM6` 指定，端口号按设备管理器调整。一次运行一个同步脚本。开发板可以接 USB 电源或充电宝供电。

屏幕内容已旋转 180°。电脑端和开发板仍使用原有接线。

根据接线照片配置的 ST7789 接线如下。

| 屏幕 | ESP32-S3 | 线色 |
| --- | --- | --- |
| GND | GND | 灰 |
| VCC | 3V3 | 紫 |
| SCL | GPIO12 | 蓝 |
| SDA | GPIO11 | 绿 |
| RES | GPIO8 | 黄 |
| DC | GPIO9 | 橙 |
| CS | GPIO10 | 红 |
| BLK | GPIO18 | 棕 |

固件采用 MicroPython。更新显示程序前，先退出电脑端同步以释放串口，再运行 `python upload.py --port COM6`，将端口号替换成设备管理器中开发板的端口。无需 Arduino。

换 Wi-Fi 时，可通过 USB 运行 `python upload.py --wifi-qr <二维码图片路径>`。密码写入开发板的 `wifi.json`。ESP32-S3 支持 2.4 GHz Wi-Fi。
