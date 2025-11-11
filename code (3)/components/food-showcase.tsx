"use client"

import { Card } from "@/components/ui/card"

interface FoodItem {
  id: string
  name: string
  image: string
  calories: number
  protein: string
  category: string
}

const foods: FoodItem[] = [
  {
    id: "1",
    name: "Ngô tươi",
    image:
      "https://hebbkx1anhila5yf.public.blob.vercel-storage.com/79d728f1507c54f141660e8a0d96d6e3-cjRNr9eyZe64sgysePndZcZ8tRvmQ3.jpg",
    calories: 86,
    protein: "3.3g",
    category: "Ngũ cốc",
  },
  {
    id: "2",
    name: "Cà chua",
    image:
      "https://hebbkx1anhila5yf.public.blob.vercel-storage.com/20b40116abc3fec2309367254cf5b4dd-zQdsduOBVsQk82x5k4RTj34PWbEgdD.jpg",
    calories: 18,
    protein: "0.9g",
    category: "Rau quả",
  },
  {
    id: "3",
    name: "Nèspouly",
    image:
      "https://hebbkx1anhila5yf.public.blob.vercel-storage.com/ad33c9870da3125a78587c8f3f119b19-SR0EeD11qeXnW57oOGjRoUIB47C4fw.jpg",
    calories: 61,
    protein: "0.4g",
    category: "Trái cây",
  },
]

export default function FoodShowcase() {
  return (
    <section className="bg-neutral-50 py-16 lg:py-24">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-4xl lg:text-5xl font-bold text-neutral-900 mb-4">
            Nhận diện <span className="text-secondary">các loại thực phẩm</span>
          </h2>
          <p className="text-lg text-neutral-600 max-w-2xl mx-auto">
            Ứng dụng của chúng tôi có thể nhận diện hàng ngàn loại thực phẩm khác nhau và cung cấp thông tin dinh dưỡng
            tức thì
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          {foods.map((food) => (
            <Card key={food.id} className="overflow-hidden group hover:shadow-xl transition-shadow bg-white">
              <div className="relative h-64 overflow-hidden bg-neutral-200">
                <img
                  src={food.image || "/placeholder.svg"}
                  alt={food.name}
                  className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
              </div>
              <div className="p-6">
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <p className="text-sm font-semibold text-emerald-600 uppercase tracking-wide">{food.category}</p>
                    <h3 className="text-xl font-bold text-neutral-900">{food.name}</h3>
                  </div>
                </div>
                <div className="flex gap-6 pt-4 border-t border-neutral-200">
                  <div>
                    <p className="text-xs text-neutral-500 uppercase tracking-wide mb-1">Calo</p>
                    <p className="text-lg font-bold text-neutral-900">{food.calories}</p>
                  </div>
                  <div>
                    <p className="text-xs text-neutral-500 uppercase tracking-wide mb-1">Protein</p>
                    <p className="text-lg font-bold text-emerald-600">{food.protein}</p>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
