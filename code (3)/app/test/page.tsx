export default function TestPage() {
  return (
    <div className="min-h-screen bg-red-500 p-8">
      <h1 className="text-4xl font-bold text-white">Test Page Working!</h1>
      <p className="text-white mt-4">
        Nếu bạn thấy text này thì website đã hoạt động.
      </p>
      <div className="mt-8 p-4 bg-white rounded-lg">
        <h2 className="text-xl font-semibold text-black">Test Component</h2>
        <p className="text-gray-600">Tailwind CSS đang hoạt động.</p>
      </div>
    </div>
  )
}