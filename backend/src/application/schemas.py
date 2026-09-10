from pydantic import BaseModel, Field


class ProductMacros(BaseModel):
    fat: str
    carbs: str
    protein: str
    kcal: str


class ProductSave(BaseModel):
    name: str = Field(max_length=80)
    description: str = Field(max_length=255)
    price: int = Field(gt=0)
    ingredients: str = Field(max_length=255)
    weight: str = Field(max_length=16)
    macros: ProductMacros
