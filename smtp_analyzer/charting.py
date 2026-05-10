from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt


def write_pie_chart(labels: list[str], values: list[int], output_path: Path) -> None:
    if not values:
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 8))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
    ax.axis("equal")
    ax.set_title("Sender-wise Email Contribution")
    fig.tight_layout()
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
