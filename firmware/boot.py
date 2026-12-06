# boot.py 在每次上电时最先运行。
# 初学者不需要修改；网络、传感器和 MQTT 逻辑都在 main.py。
import gc

gc.collect()
