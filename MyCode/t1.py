from pynput import keyboard
import time
from metadrive.component.sensors.rgb_camera import RGBCamera
from metadrive.utils.doc_utils import generate_gif
# 存储当前按下的所有键
current_keys = set()

def on_press(key):
    try:
        current_keys.add(key.char)
    except AttributeError:
        current_keys.add(key)

def on_release(key):
    if hasattr(key, 'char') and key.char in current_keys:
        current_keys.remove(key.char)
    if key == keyboard.Key.esc:
        return False


# 启动监听器
listener = keyboard.Listener(on_press=on_press, on_release=on_release)
listener.start()

from metadrive import MetaDriveEnv
from pynput import keyboard
from metadrive.component.map.base_map import BaseMap
from metadrive.component.map.pg_map import MapGenerateMethod

map_config={BaseMap.GENERATE_TYPE: MapGenerateMethod.BIG_BLOCK_SEQUENCE, 
            BaseMap.GENERATE_CONFIG: "SCS",  # 3 block
            BaseMap.LANE_WIDTH: 4,
            BaseMap.LANE_NUM: 1}

if __name__ == "__main__":
    config = dict(
        use_render=True,
        manual_control=False,
        traffic_density=0.0,
        num_scenarios=10000,
        random_agent_model=False,
        on_continuous_line_done=True,
        out_of_route_done=True,
        image_observation=True,
        sensors=dict(rgb_camera=(RGBCamera, 320, 180)),
        norm_pixel=False,
        vehicle_config=dict(show_lidar=False, show_navi_mark=False, show_line_to_navi_mark=False),
        map_config=map_config,
    )

    env = MetaDriveEnv(config)
    frames = []
    try:
        o, _ = env.reset(seed=21)
        start = time.time()
        for i in range(1, 1000000000):
            throttle_brake = 0
            steer = 0

            if 'i' in current_keys:
                throttle_brake = 1
            elif 'k' in current_keys:
                throttle_brake = -1

            if 'j' in current_keys:
                steer = 1
            elif 'l' in current_keys:
                steer = -1

            o, r, tm, tc, info = env.step([steer,throttle_brake])
#             print(o)
            ret=o["image"][..., -1]
            frames.append(ret[..., ::-1])
            text={
                "Keyboard Control": "I,J,K,L",
            } 
            env.render(
                text
            )
            # print(r, tm, tc, info)
            if info["arrive_dest"]:
                print('到达终点', info["episode_length"],'得分', info["episode_reward"])
                print(f'花费时间 {time.time()-start}秒')
                generate_gif(frames, gif_name="mannual-control.gif")
                break
            if tm:
                print('失败，重新开始')
                env.reset(env.current_seed)

    finally:
        env.close()

#程序运行效果gif文件将生成在"metadrive\workspace\mannual-control.gif"
