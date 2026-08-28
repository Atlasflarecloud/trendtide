"""SEO calculator helpers for KGR / EKGR / KDROI."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class KeywordSeoMetrics:
    keyword: str
    intitle_count: int | None = None
    monthly_volume: int | None = None
    kd: float | None = None
    backlink_cost_usd: float | None = None
    click_value_usd: float = 0.1

    @property
    def kgr(self) -> float | None:
        if not self.intitle_count or not self.monthly_volume:
            return None
        return self.intitle_count / self.monthly_volume

    @property
    def ekgr(self) -> float | None:
        if not self.intitle_count or not self.monthly_volume or self.kd is None:
            return None
        return self.intitle_count * (1 + self.kd / 100) / self.monthly_volume

    @property
    def estimated_backlink_cost_usd(self) -> float | None:
        if self.backlink_cost_usd and self.backlink_cost_usd > 0:
            return self.backlink_cost_usd
        if self.kd is None:
            return None
        return max(200.0, (self.kd + 1) * 50.0)

    @property
    def kdroi(self) -> float | None:
        if not self.monthly_volume:
            return None
        backlink_cost = self.estimated_backlink_cost_usd
        if not backlink_cost:
            return None
        annual_value = self.monthly_volume / 30 * self.click_value_usd * 365
        return ((annual_value / backlink_cost) - 1) * 100

    def verdict(self) -> str:
        if self.kgr is not None and self.kgr < 0.25:
            kgr_text = "KGR 低"
        elif self.kgr is not None:
            kgr_text = "KGR 偏高"
        else:
            kgr_text = "KGR 缺失"

        if self.kdroi is not None and self.kdroi > 100:
            roi_text = "KDROI 优先"
        elif self.kdroi is not None and self.kdroi >= 0:
            roi_text = "KDROI 复核"
        elif self.kdroi is not None:
            roi_text = "KDROI 偏弱"
        else:
            roi_text = "KDROI 缺失"

        return f"{kgr_text} / {roi_text}"
