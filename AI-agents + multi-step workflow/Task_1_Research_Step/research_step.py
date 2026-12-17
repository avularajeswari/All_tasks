
import asyncio

from mock_search import mock_web_search
from database import save_research
from audit_log import log_event


async def research_prospect(company_name, run_id, semaphore):

    async with semaphore:

        log_event(run_id, "prospect_started", {
            "company": company_name
        })

        log_event(run_id, "search_started", {
            "company": company_name
        })

        try:
            result = await mock_web_search(company_name)

            if result is None:
                log_event(run_id, "search_no_result", {
                    "company": company_name
                })

                save_research(run_id, company_name, None)

                log_event(run_id, "database_saved", {
                    "company": company_name,
                    "status": "no research"
                })

                log_event(run_id, "prospect_completed", {
                    "company": company_name,
                    "status": "no research"
                })

                return "no research"

            log_event(run_id, "search_completed", {
                "company": company_name
            })

            save_research(run_id, company_name, result)

            log_event(run_id, "database_saved", {
                "company": company_name,
                "status": "researched"
            })

            log_event(run_id, "prospect_completed", {
                "company": company_name,
                "status": "researched"
            })

            return "researched"

        except Exception as error:
            log_event(run_id, "prospect_error", {
                "company": company_name,
                "error": str(error)
            })
            raise


async def run_research(prospects, run_id):

    semaphore = asyncio.Semaphore(3)

    log_event(run_id, "research_run_started", {
        "total_prospects": len(prospects),
        "concurrency_limit": 3
    })

    tasks = [
        research_prospect(company, run_id, semaphore)
        for company in prospects
    ]

    results = await asyncio.gather(*tasks)

    researched = results.count("researched")
    no_research = results.count("no research")

    log_event(run_id, "research_run_completed", {
        "total": len(prospects),
        "researched": researched,
        "no_research": no_research
    })

    return researched, no_research
