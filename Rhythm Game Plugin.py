#警告 禁止用於連線遊戲 會被封帳號
#Warning: Prohibited for use in online games. Accounts will be banned.
'''
電腦音遊通用
使用方法
1安裝py並執行此程式
2執行此程式
3執行會看到一個視窗 把音遊軌道寬度重疊到視窗 並盡量放在上面80%位置以得到最好效果
4按下w或s調整時機 如果再高於判定線 按w 反之按s
5調整按鍵 預設dfjk 七軌改成"sdf jkl"就可以

注意 偵測白鍵區域區域可以微調參數
警告 這在連線遊戲算作弊 請在離線 或私服 或自己做的音遊做執行
'''
#警告 禁止用於連線遊戲 會被被封帳號
from pynput.keyboard import Key, Listener, Controller
import numpy as np
import cv2
import time
import pygame
from mss import mss
import threading

tim = 0.0  # 偏移量初始值
HOLD_DELAY = 0.28#初始延遲時間
# --------------------
# 參數設定
# --------------------
main_keys = list("dfjk")
NOTE_COUNT = len(main_keys)
MONITOR = {"top": 300, "left": 870, "width": 200, "height": 8}#偵測的位置 x 300到500 y870到878 如果寬度太寬太窄 可以改width
NOTE_WIDTH = MONITOR["width"] // NOTE_COUNT

# --------------------
# 初始化
# --------------------
keyboard = Controller()
sct = mss()
pygame.init()
screen = pygame.display.set_mode((MONITOR["width"], MONITOR["height"]))
pygame.display.set_caption("音遊白鍵助手")
font = pygame.font.SysFont("Arial", 14)

holding_keys = [False] * NOTE_COUNT
key_states = [False] * NOTE_COUNT
press_queue = []   # (觸發時間, key_index)
release_queue = [] # (觸發時間, key_index)


# --------------------
# 鍵盤調整延遲用
# --------------------
def on_press(key):
    global tim
    try:
        if key.char == 'w':
            tim += 0.01
            print(f"tim + → {HOLD_DELAY + tim:.5f}")
        elif key.char == 's':
            tim -= 0.01
            print(f"tim - → {HOLD_DELAY + tim:.5f}")
    except AttributeError:
        pass

def start_key_listener():
    listener = Listener(on_press=on_press)
    listener.daemon = True  # 讓它不會阻塞主程式
    listener.start()

# --------------------
# 偵測白鍵區域
# --------------------
def detect_white_zones(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mask = cv2.inRange(gray, 170, 255)#白色範圍定義 灰階170到255
    kernel = np.ones((2, 2), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    zone_hits = []
    for i in range(NOTE_COUNT):
        x_start = i * NOTE_WIDTH
        roi = mask[:, x_start:x_start + NOTE_WIDTH]
        white_pixel_count = cv2.countNonZero(roi)
        zone_hits.append(white_pixel_count > 80)#多少白色算有觸發
    return zone_hits

# --------------------
# 畫面更新
# --------------------
def draw_screen(frame, zone_hits):
    surf = pygame.surfarray.make_surface(cv2.transpose(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
    screen.blit(pygame.transform.flip(surf, True, False), (0, 0))

    for i in range(NOTE_COUNT):
        color = (255, 255, 255) if zone_hits[i] else (0, 0, 0)
        pygame.draw.rect(screen, color, (i * NOTE_WIDTH, 0, NOTE_WIDTH, MONITOR["height"]), 2)
        text = font.render(f"{main_keys[i]}", True, (255, 255, 255))
        screen.blit(text, (i * NOTE_WIDTH + 3, 40))
        if holding_keys[i]:
            pygame.draw.circle(screen, (0, 255, 0), (i * NOTE_WIDTH + NOTE_WIDTH // 2, 10), 4)

    pygame.display.flip()

# --------------------
# 主迴圈
# --------------------
#警告 禁止用於連線遊戲 會被被封帳號
def main_loop():
    global press_queue, release_queue
    print("開始音遊白鍵助手（延遲按下與放開）... 按 W/S 可調整延遲，Ctrl+C 或關閉視窗結束")

    try:
        while True:
            print(f"目前延遲: {HOLD_DELAY + tim:.5f}", end="\r")
            current_time = time.perf_counter()
            img = np.array(sct.grab(MONITOR))
            frame = img[:, :, :3]
            white_hits = detect_white_zones(frame)

            for i in range(NOTE_COUNT):
                if white_hits[i] and not key_states[i]:
                    press_queue.append((current_time + HOLD_DELAY + tim, i))
                elif not white_hits[i] and key_states[i]:
                    release_queue.append((current_time + HOLD_DELAY + tim, i))
                key_states[i] = white_hits[i]

            new_press_queue = []
            for trigger_time, key_index in press_queue:
                if current_time >= trigger_time:
                    if not holding_keys[key_index]:
                        keyboard.press(main_keys[key_index])
                        holding_keys[key_index] = True
                else:
                    new_press_queue.append((trigger_time, key_index))
            press_queue = new_press_queue

            new_release_queue = []
            for trigger_time, key_index in release_queue:
                if current_time >= trigger_time:
                    if holding_keys[key_index]:
                        keyboard.release(main_keys[key_index])
                        holding_keys[key_index] = False
                else:
                    new_release_queue.append((trigger_time, key_index))
            release_queue = new_release_queue

            draw_screen(frame, white_hits)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

    except KeyboardInterrupt:
        print("\n中止中，釋放所有鍵...")
        for i in range(NOTE_COUNT):
            if holding_keys[i]:
                keyboard.release(main_keys[i])
        pygame.quit()

# ------------------
# 程式進入點
# ------------------
#警告 禁止用於連線遊戲 會被被封帳號
if __name__ == "__main__":
    start_key_listener()  # 啟動鍵盤監聽
    main_loop()

