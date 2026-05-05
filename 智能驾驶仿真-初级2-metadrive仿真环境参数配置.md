# 智能驾驶仿真-初级2-metadrive仿真环境参数配置
ROBOTAC数字仿真挑战赛
2025年12月26日

---

## 地图配置参数
```python
map_config= {
    BaseMap.GENERATE_TYPE: MapGenerateMethod.BIG_BLOCK_SEQUENCE,
    BaseMap.GENERATE_CONFIG: "SCS",  # 3 block
    BaseMap.LANE_WIDTH: 4,
    BaseMap.LANE_NUM: 1
}
```
map_config定义了生成地图的类型，"SCS"表示地图由**直道-弯道-直道**3块构成，车道宽度4米，每个方向一个车道。

### 地图样式
Straight、Fork、Roundabout、Curve、T-intersection、Intersection
5Blocks、20 Blocks、7Blocks

已有的地图类型，为了简化目前主要考虑**直道和弯道**两种类型组合，其它类型可以自行组合尝试。

---

## 环境配置参数
```python
if __name__ == "__main__":
    config = dict(
        use_render=True,
        manual_control=True,
        traffic_density=0.0,
        num_scenarios=10000,
        random_agent_model=False,
        on_continuous_line_done=True,
        out_of_route_done=True
    )
```

### 参数说明
- **use_render**：是否渲染图像，调试时建议打开，训练模型时可以关闭以加快速度
- **manual_control**：是否手动控制，使用默认的自动控制策略时需要打开
- **traffic_density**：交通复杂度，0代表没有别的车辆，最大为1
- **on_continuous_line_done / out_of_route_done**：踩黄色实线和驶出道路都将中止本次仿真

```python
env = MetaDriveEnv(config)
try:
    o, _ = env.reset(seed=21)
    env.agent.expert_takeover = True
    if tm:
        env.reset(env.current_seed)
        print('失败,重新开始')
        env.agent.expert_takeover = True
```
- **seed**：随机数种子，环境reset的时候传入新seed值会导致地图变化

---

## 核心step函数
```python
def step(self, action: ActType) -> tuple[ObsType, float, bool, bool, dict]:
```

### 返回值（五元组）
1. **observation (ObsType)**：执行动作后的新观测值（状态）
2. **reward (float)**：执行动作后从环境获得的即时奖励数值
3. **terminated (bool)**：是否达到终止状态，为True需调用reset()
4. **truncated (bool)**：是否因外部截断结束（如超最大步数），为True需重置环境
5. **info (dict)**：辅助诊断信息字典，通常不直接用于训练

step函数是与环境进行交互的主要接口。

---

## 状态空间和动作空间
### 状态空间
状态空间是指环境的观测数据，在这里是摄像头画面，后续编写自动驾驶算法程序时需要基于图像做出判断。

```python
o, r, tm, tc, info = env.step([steer, throttle_brake])
```

### 动作空间参数
- **steer**：转向动作，取值**-1~1**，代表右转最大值到左转最大值
- **throttle_brake**：加速减速动作，取值**-1~1**，代表最大刹车到最大油门

动作空间是指车辆采取的控制，这里代表左转/右转、加速/刹车。

---

## 顶部视图渲染
默认3D渲染视图比较耗费性能，如果运行帧率不佳可以尝试使用**topdown**视图加快调试效率。

```python
for i in range(100):
    env.step([0, 0])
    if i >= 0:
        env.render(
            mode="topdown",
            window=False,
            screen_size=(400, 200),
            screen_record=True,
            text={"Step": i}
        )
env.top_down_renderer.generate_gif(gif_name="top-down.gif")
```

---

## 尝试手动设置动作
### 1. 直线加速
```python
for i in range(100):
    env.step([0, 0.5])
    if i >= 0:
        env.render(
            mode="topdown",
            window=False,
            screen_size=(400, 200),
            screen_record=True,
            text={"Step": i}
        )
env.top_down_renderer.generate_gif(gif_name="straight.gif")
```
将throttle_brake设为0.5，车辆会持续加速。

### 2. 转向转圈
```python
for i in range(200):
    env.step([0.5, 0.5])
    if i >= 0:
        env.render(
            mode="topdown",
            window=False,
            screen_size=(400, 200),
            screen_record=True,
            text={"Step": i}
        )
env.top_down_renderer.generate_gif(gif_name="turn.gif")
```
将throttle_brake和steer都设为0.5，车辆会转圈。

---

## 总结
- 了解了地图与环境的配置参数作用
- 了解了状态空间和动作空间的概念
- 尝试设置状态指令控制车辆运行
- 使用顶部视图录制并查看运行效果

