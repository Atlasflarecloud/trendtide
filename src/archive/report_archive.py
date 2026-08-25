import json
import re
from datetime import datetime
from pathlib import Path


REPORTS_ROOT = Path("reports")
DATE_FOLDER_FORMAT = "%Y-%m-%d"
TIME_FILE_FORMAT = "%H-%M-%S"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def safe_filename(value: str) -> str:
    """将 subreddit 名称转换成适合文件名的形式。"""
    safe_value = re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_")
    return safe_value or "unknown"


class ReportArchive:
    """按日期聚合报告输出，避免每个 subreddit 单独生成日期文件夹。"""

    def __init__(self, root: Path = REPORTS_ROOT):
        self.root = root

    def save(self, subreddit: str, report_md: str, source_posts: list) -> Path:
        created_at = datetime.now()
        archive_dir = self.root / created_at.strftime(DATE_FOLDER_FORMAT)
        archive_dir.mkdir(parents=True, exist_ok=True)

        file_prefix = f"{created_at.strftime(TIME_FILE_FORMAT)}_{safe_filename(subreddit)}"
        report_path = archive_dir / f"{file_prefix}_report.md"
        data_path = archive_dir / f"{file_prefix}_data.json"

        report_path.write_text(report_md, encoding="utf-8")

        json_content = {
            "subreddit": subreddit,
            "created_at": created_at.strftime(DATETIME_FORMAT),
            "archive_date": created_at.strftime(DATE_FOLDER_FORMAT),
            "source_posts_count": len(source_posts),
            "source_posts": source_posts,
        }
        data_path.write_text(
            json.dumps(json_content, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        return archive_dir
