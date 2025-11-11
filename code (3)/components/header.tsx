"use client"

import Link from "next/link"
import { Leaf } from "lucide-react"
import { Button } from "@/components/ui/button"

export default function Header() {
  return (
    <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-neutral-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-600 to-emerald-700 flex items-center justify-center shadow-md">
              <Leaf className="w-5 h-5 text-white" />
            </div>
            <span className="font-bold text-lg text-neutral-900">Smart Nutrition AI</span>
          </div>

          <nav className="hidden md:flex items-center gap-8">
            <Link href="#" className="text-sm text-neutral-600 hover:text-emerald-600 transition font-medium">
              Trang chủ
            </Link>
            <Link href="#" className="text-sm text-neutral-600 hover:text-emerald-600 transition font-medium">
              Thực phẩm
            </Link>
            <Link href="#" className="text-sm text-neutral-600 hover:text-emerald-600 transition font-medium">
              Lời khuyên
            </Link>
            <Link href="#" className="text-sm text-neutral-600 hover:text-emerald-600 transition font-medium">
              Về chúng tôi
            </Link>
          </nav>

          <Button className="hover:bg-emerald-700 text-white shadow-md bg-secondary">Đăng nhập</Button>
        </div>
      </div>
    </header>
  )
}
