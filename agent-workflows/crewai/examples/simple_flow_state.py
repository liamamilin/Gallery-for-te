"""最小 Flow：@start → @listen，用状态传递城市名（不依赖 litellm）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task
from crewai.flow.flow import Flow, listen, start

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.3)


class CityFactFlow(Flow):
    """两步 Flow：选定城市 → Crew 写趣闻。"""

    @start()
    def pick_city(self):
        city = "杭州"
        self.state["city"] = city
        print(f"Flow state id={self.state.get('id')} city={city}")
        return city

    @listen(pick_city)
    def write_fact(self, city: str):
        agent = Agent(
            role="城市趣闻作者",
            goal="写一句与城市相关的中文趣闻",
            backstory="你写旅游短句，不编造危险信息。",
            llm=llm,
            verbose=False,
            allow_delegation=False,
        )
        task = Task(
            description=f"写一句关于「{city}」的中文趣闻，不超过 40 字。",
            expected_output="一句中文。",
            agent=agent,
        )
        crew = Crew(agents=[agent], tasks=[task], verbose=False)
        result = crew.kickoff()
        fact = result.raw if hasattr(result, "raw") else str(result)
        self.state["fact"] = fact
        return fact


if __name__ == "__main__":
    flow = CityFactFlow()
    out = flow.kickoff()
    print("FINAL:", out)
    print("STATE_CITY:", flow.state.get("city"))
    print("STATE_FACT:", flow.state.get("fact"))
