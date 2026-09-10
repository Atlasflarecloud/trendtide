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
        if self.intitle_count is None or not self.monthly_volume:
            return None
        return self.intitle_count / self.monthly_volume

    @property
    def ekgr(self) -> float | None:
        if self.intitle_count is None or not self.monthly_volume or self.kd is None:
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

    @property
    def missing_fields(self) -> list[str]:
        missing: list[str] = []
        if self.intitle_count is None:
            missing.append("intitle_count")
        if self.monthly_volume is None:
            missing.append("monthly_volume")
        if self.kd is None:
            missing.append("kd")
        return missing

    @property
    def is_complete(self) -> bool:
        return not self.missing_fields

    @property
    def decision(self) -> str:
        if not self.is_complete:
            return "待补"
        if self.kdroi is not None and self.kdroi < 0:
            return "谨慎"
        if (
            self.kgr is not None
            and self.ekgr is not None
            and self.kgr < 0.25
            and self.ekgr < 0.25
            and self.kdroi is not None
            and self.kdroi > 100
        ):
            return "优先"
        return "复核"

    @property
    def decision_rank(self) -> int:
        return {"优先": 0, "复核": 1, "待补": 2, "谨慎": 3}[self.decision]

    def verdict(self) -> str:
        if not self.is_complete:
            return f"待补：{', '.join(self.missing_fields)}"
        if self.decision == "优先":
            return "低 KGR/EKGR 且 KDROI > 100%，优先复核并建站。"
        if self.decision == "谨慎":
            return "外链成本超过预期点击价值，除非战略卡位，否则换词。"
        return "指标未同时达到优先阈值，检查 SERP、意图和成本后再决定。"

    def is_commercial_candidate(
        self, *, cpc_threshold: float = 1.5, kd_threshold: float = 30.0
    ) -> bool:
        return self.cpc > cpc_threshold and self.kd is not None and self.kd < kd_threshold
