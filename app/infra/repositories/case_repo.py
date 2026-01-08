# app/infra/repositories/case_repo.py

from sqlmodel.ext.asyncio.session import AsyncSession
from app.infra.database.models import EvaluationCase
from app.domain.interfaces import CaseRepository

class PostgresCaseRepository(CaseRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, case_data: dict) -> EvaluationCase:
        db_case = EvaluationCase(**case_data)
        self.session.add(db_case)
        await self.session.commit()
        await self.session.refresh(db_case)
        return db_case