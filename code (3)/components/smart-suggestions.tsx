import { Card } from "@/components/ui/card"
import { Lightbulb, TrendingUp, AlertTriangle } from "lucide-react"

export default function SmartSuggestions() {
  const suggestions = [
    {
      icon: Lightbulb,
      title: "Cân bằng dinh dưỡng",
      description: "Bạn đã chọn nhiều trái cây ngọt. Hãy thêm rau xanh hoặc đạm để cân bằng bữa ăn.",
      color: "text-primary",
      bgColor: "bg-primary/10",
    },
    {
      icon: TrendingUp,
      title: "Phù hợp cho thể dục",
      description: "Thành phần dinh dưỡng của bạn rất phù hợp cho những người tập gym hoặc tập luyện.",
      color: "text-success",
      bgColor: "bg-success/10",
    },
    {
      icon: AlertTriangle,
      title: "Chú ý lượng đường",
      description: "Lượng carbs khá cao. Hãy kiểm soát phần ăn nếu bạn đang giảm cân.",
      color: "text-warning",
      bgColor: "bg-warning/10",
    },
  ]

  return (
    <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
      <h2 className="text-3xl font-bold text-foreground mb-12">Lời khuyên thông minh</h2>

      <div className="grid md:grid-cols-3 gap-6">
        {suggestions.map((suggestion, index) => {
          const Icon = suggestion.icon
          return (
            <Card key={index} className="p-6">
              <div className={`w-12 h-12 rounded-lg ${suggestion.bgColor} flex items-center justify-center mb-4`}>
                <Icon className={`w-6 h-6 ${suggestion.color}`} />
              </div>
              <h3 className="text-lg font-semibold text-foreground mb-2">{suggestion.title}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{suggestion.description}</p>
            </Card>
          )
        })}
      </div>
    </section>
  )
}
