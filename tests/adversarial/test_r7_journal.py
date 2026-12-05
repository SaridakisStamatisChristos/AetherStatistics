"""Fault injection through the actual process monitor and persisted journal."""
import time

from aetherstats.api.jobs import Jobs
from aetherstats.canonical import read_json
from aetherstats.sdk import create_project


def test_transient_job_journal_failure(tmp_path, monkeypatch):
    project = create_project(tmp_path/"p")
    jobs = Jobs(tmp_path)
    original = jobs.save
    failures = []

    def fail_once(record):
        if record["state"] == "running" and not failures:
            failures.append(record["id"])
            raise OSError("injected transient journal error")
        original(record)

    monkeypatch.setattr(jobs, "save", fail_once)
    try:
        job = jobs.submit(project, "test", {"method": "distribution.normal"})
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline and jobs.get(job["id"])["state"] not in {"succeeded", "failed"}:
            time.sleep(.05)
        observed = jobs.get(job["id"])
        assert failures == [job["id"]]
        assert jobs.thread.is_alive()
        assert observed["state"] == "succeeded", observed
        assert project.manifest()["results"] == [observed["result_id"]]
        with jobs.lock:
            assert read_json(jobs.root/(job["id"]+".json"))["state"] == "succeeded"
            assert not jobs.pending_journals
    finally:
        jobs.close()
