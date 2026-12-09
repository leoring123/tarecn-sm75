class JobQueue:
    def __init__(self, state):
        self.state = state

    def enqueue(self, job):
        job_id = job.get("job_id")
        payload = {k: v for k, v in job.items() if k != "job_id"}
        self.state.upsert(job_id, "pending", payload)

    def dequeue(self):
        pending = self.state.list_by_status("pending")
        if not pending:
            return None
        job = pending[0]
        self.state.update_status(job["job_id"], "running")
        job["status"] = "running"
        return job

    def requeue_failed(self):
        failed = self.state.list_by_status("failed")
        for job in failed:
            payload = job.get("payload", {})
            retries = payload.get("retries", 0)
            attempts = payload.get("attempts", 0)
            if attempts < retries:
                payload["attempts"] = attempts + 1
                self.state.upsert(job["job_id"], "pending", payload)
            else:
                self.state.update_status(job["job_id"], "failed", error="max retries exceeded")
