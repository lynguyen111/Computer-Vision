import Header from "@/components/header"
import Hero from "@/components/hero"
import FoodShowcase from "@/components/food-showcase"
import DetectionSection from "@/components/detection-section"
import NutritionInfo from "@/components/nutrition-info"
import SmartSuggestions from "@/components/smart-suggestions"
import CalorieChart from "@/components/calorie-chart"
import Footer from "@/components/footer"

export default function Home() {
  return (
    <main className="min-h-screen bg-background">
      <Header />
      <Hero />
      <FoodShowcase />
      <DetectionSection />
      <NutritionInfo />
      <SmartSuggestions />
      <CalorieChart />
      <Footer />
    </main>
  )
}
