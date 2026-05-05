# 智能驾驶仿真-初级3-metadrive手动控制程序编写
ROBOTAC数字仿真挑战赛
2025年12月26日

---

## 准备编写手动控制程序
回到 Jupyter 目录，找到**手动控制行驶.ipynb**笔记并打开。

### 1. 键盘监听代码
```python
from pynput import keyboard
import time
from metadrive.component.sensors.rgb_camera import RGBCamera
from metadrive.utils.doc_utils import generate_gif

# 存储当前按下的所有键
current_keys = set()

def on_press(key):
    # print(key,'pressed')
    try:
        current_keys.add(key.char)  # 添加普通字符键
    except AttributeError:
        current_keys.add(key)       # 添加特殊键

def on_release(key):
    print(key,'released')
    if hasattr(key, 'char') and key.char in current_keys:
        current_keys.remove(key.char)
    if key == keyboard.Key.esc:
        return False  # 停止监听

# 启动监听器
listener = keyboard.Listener(on_press=on_press, on_release=on_release)
listener.start()
```
使用 `pynput` 读取键盘按键状态，并把字符类按键添加到一个集合中。

---

### 2. 按键映射到车辆动作
```python
throttle_brake = 0
steer = 0

print(current_keys)

if 'i' in current_keys:
    throttle_brake = 1
elif 'k' in current_keys:
    throttle_brake = -1

if 'j' in current_keys:
    steer = 1
elif 'l' in current_keys:
    steer = -1

o, r, tm, tc, info = env.step([steer, throttle_brake])
```
自定义按键与动作的控制关系：
- **i**：加速
- **k**：减速/刹车
- **j**：左转
- **l**：右转

---

### 3. 到达终点与失败处理
```python
if info["arrive_dest"]:
    print("到达终点", info["episode_length"], "得分", info["episode_reward"])
    print(f'花费时间{time.time()-start}秒')
    generate_gif(frames)

if tm:
    print('失败,重新开始')
    env.reset(env.current_seed)
    break
```
- 到达终点：输出长度、得分、耗时，生成 GIF
- 失败（撞线/驶出道路）：重置环境，重新开始

---

## 运行手动控制程序
1. 点击运行，切换到渲染窗口
2. 按键说明：**I、J、K、L** 控制小车
3. 成功完成任务会显示**得分**和**耗时**

---

## 查看摄像头画面录制
workspace 目录下会生成此次运行的摄像头画面 GIF 录制文件。

---

## 思考问题
1. **能否始终以最大速度完成驾驶？**
   不能，直道可以，弯道时转向来不及调整（安全驾驶）。

2. **如何调节加减速和转向的灵敏度？**
   修改按键按下时对应动作指令的默认值。

3. **如何让控制更顺滑？**
   动作指令的数值可以逐步增减，以平稳达到最大/最小值。

---

## 总结
- 完成了按键的监听
- 实现了按键到车辆指令的转换
- 使用手动方式跑完了一段地图

