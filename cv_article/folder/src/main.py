# -*- coding: utf-8 -*-
"""Обработка видео: детекция YOLO26n, трекинг ByteTrack, анализ бесхозности.

Псевдокод методики, реализованный ниже:

    для каждого кадра I_t:
        D_t = YOLO(I_t)
        T_t = ByteTrack(D_t)
        для каждого трека предмета багажа o:
            обновить историю координат и длительность наблюдения
            вычислить размах координат R_x, R_y
            найти треки людей в кадре
            оценить близость человека к предмету
            если предмет наблюдается устойчиво и неподвижен:
                если близкий человек отсутствует:
                    увеличить T_abs
                иначе:
                    сбросить/уменьшить T_abs
            если T_abs превышает порог и неподвижность сохраняется:
                состояние «потенциально бесхозный»
            иначе:
                состояние «сопровождается/неопределённо»
"""

import argparse

from ultralytics import YOLO

from config import CONF, T_ALARM, T_OBS, TAU_D, TAU_X, TAU_Y, BAG_CLASSES, PERSON_CLASS
from tracks import TrackStore


def person_nearby(person_boxes, bag_cx, bag_cy, tau_d=TAU_D):
    """Есть ли человек ближе tau_d до центра рамки багажа."""
    for x1, y1, x2, y2 in person_boxes:
        pcx, pcy = (x1 + x2) / 2, (y1 + y2) / 2
        if ((pcx - bag_cx) ** 2 + (pcy - bag_cy) ** 2) ** 0.5 < tau_d:
            return True
    return False


def main(video_path: str) -> None:
    store = TrackStore()

    model = YOLO("yolo26n.pt")
    results = model.track(
        source=video_path,
        tracker="bytetrack.yaml",
        conf=CONF,
        stream=True,   # потоковый режим: результаты по кадрам, траектории сохраняются
        verbose=False,
    )

    for frame_num, result in enumerate(results):
        if result.boxes is None or result.boxes.id is None:
            continue

        # Сохранение рамок, классов и track ID
        boxes = result.boxes.xyxy.cpu().numpy()
        ids = result.boxes.id.int().cpu().tolist()
        classes = result.boxes.cls.int().cpu().tolist()

        person_boxes = [
            boxes[i] for i, c in enumerate(classes) if c == PERSON_CLASS
        ]

        for i, track_id in enumerate(ids):
            cls_id = classes[i]
            if cls_id not in BAG_CLASSES:
                continue
            x1, y1, x2, y2 = boxes[i]
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2

            track = store.update(track_id, cx, cy, BAG_CLASSES[cls_id])
            nearby = person_nearby(person_boxes, cx, cy)
            track.update_absence(nearby)
            track.update_state(T_ALARM, T_OBS, TAU_X, TAU_Y)

            if track.state == "потенциально бесхозный":
                print(
                    f"[кадр {frame_num}] track {track_id} ({BAG_CLASSES[cls_id]}): "
                    f"СИГНАЛ ТРЕВОГИ — потенциально бесхозный предмет"
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Обнаружение бесхозных предметов")
    parser.add_argument("--video", required=True, help="путь к входному видео")
    args = parser.parse_args()
    main(args.video)
