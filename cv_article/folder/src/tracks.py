# -*- coding: utf-8 -*-
"""История трека и логика состояний для обнаружения бесхозных предметов."""

from collections import deque
from dataclasses import dataclass, field


@dataclass
class Track:
    """Трек багажа: история координат, счётчики наблюдения и отсутствия человека."""

    track_id: int
    cls_name: str
    history: deque = field(default_factory=lambda: deque(maxlen=60))
    class_history: list = field(default_factory=list)  # для согласования класса по истории
    t_obs: int = 0
    t_abs: int = 0
    state: str = "сопровождается/неопределённо"

    def update(self, cx: float, cy: float, cls_name: str) -> None:
        """Обновить историю координат, классов и длительность наблюдения."""
        self.history.append((cx, cy))
        self.class_history.append(cls_name)
        self.t_obs += 1

    def range_x(self) -> float:
        xs = [p[0] for p in self.history]
        return max(xs) - min(xs) if xs else 0.0

    def range_y(self) -> float:
        ys = [p[1] for p in self.history]
        return max(ys) - min(ys) if ys else 0.0

    def is_stationary(self, tau_x: float, tau_y: float) -> bool:
        """Неподвижность: R_x < tau_x и R_y < tau_y в окне W."""
        return self.range_x() < tau_x and self.range_y() < tau_y

    def stable_enough(self, t_obs: int) -> bool:
        """Устойчивое наблюдение: защита от кратковременных детекций."""
        return self.t_obs >= t_obs

    def update_absence(self, person_nearby: bool) -> None:
        """Увеличить или сбросить счётчик отсутствия близкого человека."""
        if person_nearby:
            self.t_abs = 0
        else:
            self.t_abs += 1

    def update_state(self, t_alarm: int, t_obs: int, tau_x: float, tau_y: float) -> None:
        """Присвоить состояние по совместному выполнению условий методики."""
        stationary_and_unattended = (
            self.stable_enough(t_obs)
            and self.is_stationary(tau_x, tau_y)
            and self.t_abs >= t_alarm
        )
        if stationary_and_unattended:
            self.state = "потенциально бесхозный"
        else:
            self.state = "сопровождается/неопределённо"


class TrackStore:
    """Хранилище треков; записи объединяются по track ID и времени кадра."""

    def __init__(self):
        self.tracks = {}

    def update(self, track_id: int, cx: float, cy: float, cls_name: str) -> Track:
        if track_id not in self.tracks:
            self.tracks[track_id] = Track(track_id=track_id, cls_name=cls_name)
        # Классовая метка нестабильна (handbag/backpack для одной сумки),
        # поэтому храним всю историю классов — согласование отдельной логикой.
        self.tracks[track_id].update(cx, cy, cls_name)
        return self.tracks[track_id]
