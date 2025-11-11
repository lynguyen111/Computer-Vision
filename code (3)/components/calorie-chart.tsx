"use client"

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from "recharts"
import { Card } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

export default function CalorieChart() {
  const calorieData = [
    { date: "Thứ 2", calories: 1850 },
    { date: "Thứ 3", calories: 2100 },
    { date: "Thứ 4", calories: 1950 },
    { date: "Thứ 5", calories: 2250 },
    { date: "Thứ 6", calories: 2000 },
    { date: "Thứ 7", calories: 2300 },
    { date: "Chủ nhật", calories: 1900 },
  ]

  const macroData = [
    { name: "Protein", value: 25, fill: "#10b981" },
    { name: "Carbs", value: 50, fill: "#3b82f6" },
    { name: "Fat", value: 25, fill: "#f59e0b" },
  ]

  return (
    <section className="bg-muted/30 py-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 className="text-3xl font-bold text-foreground mb-12">Biểu đồ và thống kê</h2>

        <Card className="p-8">
          <Tabs defaultValue="calories" className="w-full">
            <TabsList className="grid w-full grid-cols-2 mb-8">
              <TabsTrigger value="calories">Calo theo tuần</TabsTrigger>
              <TabsTrigger value="macros">Thành phần dinh dưỡng</TabsTrigger>
            </TabsList>

            <TabsContent value="calories" className="w-full">
              <div className="w-full h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={calorieData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis dataKey="date" stroke="#9ca3af" />
                    <YAxis stroke="#9ca3af" />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#fff", border: "1px solid #e5e7eb", borderRadius: "8px" }}
                      labelStyle={{ color: "#1f2937" }}
                    />
                    <Line
                      type="monotone"
                      dataKey="calories"
                      stroke="#3b82f6"
                      strokeWidth={3}
                      dot={{ fill: "#3b82f6", r: 5 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </TabsContent>

            <TabsContent value="macros" className="w-full">
              <div className="w-full h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={macroData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis dataKey="name" stroke="#9ca3af" />
                    <YAxis stroke="#9ca3af" />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#fff", border: "1px solid #e5e7eb", borderRadius: "8px" }}
                      labelStyle={{ color: "#1f2937" }}
                    />
                    <Bar dataKey="value" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </TabsContent>
          </Tabs>
        </Card>
      </div>
    </section>
  )
}
