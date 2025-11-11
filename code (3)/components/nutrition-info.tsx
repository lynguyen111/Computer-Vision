"use client"

import { Card } from "@/components/ui/card"
import { AlertCircle } from "lucide-react"

interface NutritionItem {
  name: string
  calories: number
  protein: number
  carbs: number
  fat: number
}

export default function NutritionInfo() {
  const nutritionData: NutritionItem[] = [
    { name: "Táo", calories: 52, protein: 0.3, carbs: 14, fat: 0.2 },
    { name: "Chuối", calories: 89, protein: 1.1, carbs: 23, fat: 0.3 },
    { name: "Cam", calories: 47, protein: 0.9, carbs: 12, fat: 0.3 },
  ]

  const totalCalories = nutritionData.reduce((sum, item) => sum + item.calories, 0)

  return (
    <section className="bg-muted/30 py-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 className="text-3xl font-bold text-foreground mb-12">Thông tin dinh dưỡng</h2>

        <div className="grid md:grid-cols-2 gap-8">
          {/* Nutrition Table */}
          <Card className="overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-primary/10 border-b border-border">
                  <tr>
                    <th className="text-left px-4 py-3 font-semibold text-foreground">Thực phẩm</th>
                    <th className="text-right px-4 py-3 font-semibold text-foreground">Calo (kcal)</th>
                    <th className="text-right px-4 py-3 font-semibold text-foreground">Protein (g)</th>
                    <th className="text-right px-4 py-3 font-semibold text-foreground">Carb (g)</th>
                    <th className="text-right px-4 py-3 font-semibold text-foreground">Fat (g)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {nutritionData.map((item) => (
                    <tr key={item.name} className="hover:bg-muted/50 transition">
                      <td className="px-4 py-3 font-medium text-foreground">{item.name}</td>
                      <td className="text-right px-4 py-3 text-muted-foreground">{item.calories}</td>
                      <td className="text-right px-4 py-3 text-muted-foreground">{item.protein}</td>
                      <td className="text-right px-4 py-3 text-muted-foreground">{item.carbs}</td>
                      <td className="text-right px-4 py-3 text-muted-foreground">{item.fat}</td>
                    </tr>
                  ))}
                  <tr className="bg-primary/10 font-semibold">
                    <td className="px-4 py-3 text-foreground">Tổng cộng</td>
                    <td className="text-right px-4 py-3 text-foreground">{totalCalories}</td>
                    <td className="text-right px-4 py-3 text-foreground">
                      {nutritionData.reduce((sum, item) => sum + item.protein, 0).toFixed(1)}
                    </td>
                    <td className="text-right px-4 py-3 text-foreground">
                      {nutritionData.reduce((sum, item) => sum + item.carbs, 0).toFixed(0)}
                    </td>
                    <td className="text-right px-4 py-3 text-foreground">
                      {nutritionData.reduce((sum, item) => sum + item.fat, 0).toFixed(1)}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </Card>

          {/* Quick Stats */}
          <div className="space-y-4">
            <Card className="p-6 border-l-4 border-l-primary bg-primary/5">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 rounded-lg bg-primary/20 flex items-center justify-center flex-shrink-0">
                  <span className="text-2xl font-bold text-primary">{totalCalories}</span>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Tổng năng lượng</p>
                  <p className="text-lg font-semibold text-foreground">kcal</p>
                </div>
              </div>
            </Card>

            <Card className="p-6 border-l-4 border-l-success bg-success/5">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 rounded-lg bg-success/20 flex items-center justify-center flex-shrink-0">
                  <span className="text-2xl font-bold text-success">2.3g</span>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">Tổng Protein</p>
                  <p className="text-lg font-semibold text-foreground">Nhân tố quan trọng</p>
                </div>
              </div>
            </Card>

            <Card className="p-4 border border-warning/30 bg-warning/5">
              <div className="flex gap-3">
                <AlertCircle className="w-5 h-5 text-warning flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-medium text-warning">Gợi ý</p>
                  <p className="text-xs text-muted-foreground mt-1">
                    Bạn đã chọn các thực phẩm giàu carbs. Cân bằng với rau xanh ít calo để ăn uống lành mạnh hơn.
                  </p>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </section>
  )
}
