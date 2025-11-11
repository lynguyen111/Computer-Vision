import { Sparkles, ArrowRight } from "lucide-react"
import { Button } from "@/components/ui/button"

export default function Hero() {
  return (
    <section className="relative bg-white overflow-hidden pt-12 pb-20 lg:py-32">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-emerald-100/30 rounded-full blur-3xl"></div>
        <div className="absolute -bottom-20 -left-40 w-80 h-80 bg-orange-100/20 rounded-full blur-3xl"></div>
      </div>

      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Left content */}
          <div className="text-muted border-0 rounded-4xl bg-[rgba(252,206,177,1)]">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-emerald-200 bg-secondary ml-3.5 mb-1">
              <Sparkles className="w-4 h-4 text-card" />
              
            </div>

            <h1 className="text-5xl lg:text-6xl font-bold mb-6 leading-tight text-balance font-serif border-0 mr-0 px-0.5 ml-8 text-foreground">
              Nhận diện thực phẩm <span className="text-secondary-foreground"></span>
            </h1>

            <p className="text-lg mb-8 leading-relaxed text-balance max-w-xl px-0 ml-9 text-foreground">
              Chụp ảnh hoặc tải lên thực phẩm để nhận thông tin dinh dưỡng chi tiết, calo, protein, và lời khuyên sức
              khỏe từ trí tuệ nhân tạo
            </p>

            <div className="flex flex-col sm:flex-row gap-4">
              <Button size="lg" className="hover:bg-emerald-700 text-white shadow-lg group bg-secondary mx-10">
                Bắt đầu ngay
                <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition" />
              </Button>
              
            </div>

            <div className="flex gap-8 mt-12 pt-8 border-t border-neutral-200">
              <div>
                <p className="text-2xl font-bold px-3.5 text-foreground">1M+</p>
                <p className="text-sm text-foreground">Thực phẩm được nhận diện</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-foreground">98%</p>
                <p className="text-sm text-foreground">Độ chính xác AI</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-foreground">24/7</p>
                <p className="text-sm text-secondary-foreground">Hỗ trợ sẵn sàng</p>
              </div>
            </div>
          </div>

          {/* Right - Featured food images */}
          <div className="hidden lg:flex relative h-[600px]">
            <div className="absolute top-0 right-0 w-64 h-80 rounded-2xl overflow-hidden shadow-2xl border-4 border-white">
              <img
                src="/images/design-mode/79d728f1507c54f141660e8a0d96d6e3.jpg"
                alt="Fresh corn - nutritious grain"
                className="w-full h-full object-cover"
              />
            </div>
            <div className="absolute bottom-0 left-0 w-64 h-80 rounded-2xl overflow-hidden shadow-2xl border-4 border-white">
              <img
                src="/images/design-mode/20b40116abc3fec2309367254cf5b4dd.jpg"
                alt="Fresh tomatoes - vitamin rich"
                className="w-full h-full object-cover"
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
