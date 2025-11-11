import { Leaf } from "lucide-react"

export default function Footer() {
  return (
    <footer className="bg-foreground text-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid md:grid-cols-4 gap-8 mb-8">
          <div>
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 rounded-lg bg-background flex items-center justify-center">
                <Leaf className="w-5 h-5 text-foreground" />
              </div>
              <span className="font-bold text-lg">Smart Nutrition AI</span>
            </div>
            <p className="text-sm text-background/70">Ứng dụng nhận diện thực phẩm bằng AI tiên tiến.</p>
          </div>

          <div>
            <h4 className="font-semibold mb-4">Sản phẩm</h4>
            <ul className="space-y-2 text-sm text-background/70">
              <li>
                <a href="#" className="hover:text-background transition">
                  Tính năng
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-background transition">
                  Giá cả
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-background transition">
                  Cộng đồng
                </a>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="font-semibold mb-4">Công ty</h4>
            <ul className="space-y-2 text-sm text-background/70">
              <li>
                <a href="#" className="hover:text-background transition">
                  Về chúng tôi
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-background transition">
                  Tin tức
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-background transition">
                  Liên hệ
                </a>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="font-semibold mb-4">Hỗ trợ</h4>
            <ul className="space-y-2 text-sm text-background/70">
              <li>
                <a href="#" className="hover:text-background transition">
                  Tài liệu
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-background transition">
                  FAQ
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-background transition">
                  Phản hồi
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-background/20 pt-8">
          <p className="text-center text-sm text-background/60">
            © 2025 Smart Nutrition AI. Powered by YOLOv8 + AI Vision. Tất cả quyền được bảo lưu.
          </p>
        </div>
      </div>
    </footer>
  )
}
