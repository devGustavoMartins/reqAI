from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

class CreateAnalysis(StrictModel):
    project_name: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=20, max_length=20000)

class Retry(StrictModel):
    guidance: str = Field(min_length=5, max_length=5000)

class Review(StrictModel):
    decision: Literal['APROVADA', 'REJEITADA']
    notes: str = Field(default='', max_length=5000)

class Need(StrictModel):
    id: str = Field(pattern=r'^N\d{3}$')
    description: str = Field(min_length=1)
    source_quote: str = Field(min_length=1)

class Interpretation(StrictModel):
    summary: str = Field(min_length=1)
    needs: list[Need] = Field(min_length=1)
    ambiguities: list[str]
    questions: list[str]
    contradictions: list[str]

class Requirement(StrictModel):
    id: str = Field(pattern=r'^(RF|RNF)\d{3}$')
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    type: Literal['funcional', 'nao_funcional']
    priority: Literal['alta', 'media', 'baixa']
    source_ids: list[str] = Field(min_length=1)
    status: Literal['confirmado', 'pendente_validacao']
    clarification_dependencies: list[str]

    @model_validator(mode='after')
    def consistent(self):
        prefix = 'RF' if self.type == 'funcional' else 'RNF'
        if not self.id.startswith(prefix):
            raise ValueError('Tipo e identificador incompatíveis')
        if self.clarification_dependencies and self.status != 'pendente_validacao':
            raise ValueError('Dependências exigem validação')
        return self

class Specification(StrictModel):
    requirements: list[Requirement] = Field(min_length=1)

class Criterion(StrictModel):
    id: str = Field(pattern=r'^CA\d{3}$')
    requirement_id: str
    description: str = Field(min_length=1)

class TestCase(StrictModel):
    id: str = Field(pattern=r'^CT\d{3}$')
    requirement_id: str
    given: str = Field(min_length=1)
    when: str = Field(min_length=1)
    then: str = Field(min_length=1)

class Quality(StrictModel):
    criteria: list[Criterion]
    test_cases: list[TestCase]
    untestable_requirement_ids: list[str]
    inconsistencies: list[str]

class Result(StrictModel):
    interpretation: Interpretation
    specification: Specification
    quality: Quality

    @model_validator(mode='after')
    def references(self):
        groups = [self.interpretation.needs, self.specification.requirements,
                  self.quality.criteria, self.quality.test_cases]
        for group in groups:
            ids = [x.id for x in group]
            if len(ids) != len(set(ids)):
                raise ValueError('Identificadores duplicados')
        needs = {n.id for n in self.interpretation.needs}
        reqs = {r.id for r in self.specification.requirements}
        for r in self.specification.requirements:
            if not set(r.source_ids) <= needs:
                raise ValueError('Origem inexistente')
        linked = self.quality.criteria + self.quality.test_cases
        if any(x.requirement_id not in reqs for x in linked):
            raise ValueError('Referência a requisito inexistente')
        untestable = set(self.quality.untestable_requirement_ids)
        if not untestable <= reqs:
            raise ValueError('Requisito não testável inexistente')
        for r in reqs - untestable:
            if not any(c.requirement_id == r for c in self.quality.criteria) or not any(t.requirement_id == r for t in self.quality.test_cases):
                raise ValueError('Requisito sem cobertura QA')
        return self
