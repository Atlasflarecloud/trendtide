"""SEO calculator helpers for KGR / EKGR / KDROI."""

from __future__ import annotations

from dataclasses import dataclass

KD_TO_REF_DOMAINS = [
    (10, 5),
    (20, 20),
    (30, 40),
    (40, 70),
    (50, 120),
    (60, 200),
    (70, 320),
    (80, 500),
    (90, 750),
    (100, 1100),
]

REF_DOMAIN_UNIT_COST = [
    (5, 180.0),
    (10, 140.0),
    (20, 102.75),
    (40, 90.0),
    (80, 75.0),
    (10_000, 65.0),
]


def estimate_referring_domains_from_kd(kd: float) -> int:
    if kd <= 0:
        return 0
    for threshold, domains in KD_TO_REF_DOMAINS:
        if kd <= threshold:
            return domains
    return 1300


def estimate_ref_domain_unit_cost(ref_domains: int) -> float:
    for threshold, cost in REF_DOMAIN_UNIT_COST:
        if ref_domains <= threshold:
            return cost
    return 65.0


@dataclass(slots=True)
class KeywordSeoMetrics:
    keyword: str
    intitle_count: int | None = None
    monthly_volume: int | None = None
    kd: float | None = None
    backlink_cost_usd: float | None = None
    click_value_usd: float = 0.1

    @property
    def cpc(self) -> float:
        return self.click_value_usd

    @property
    def estimated_referring_domains(self) -> int | None:
        if self.kd is None:
            return None
        return estimate_referring_domains_from_kd(self.kd)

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
        ref_domains = self.estimated_referring_domains or 0
        if ref_domains <= 0:
            return 200.0
        return ref_domains * estimate_ref_domain_unit_cost(ref_domains)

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

    def is_commercial_candidate(
        self, *, cpc_threshold: float = 1.5, kd_threshold: float = 30.0
    ) -> bool:
        return self.cpc > cpc_threshold and self.kd is not None and self.kd < kd_threshold
