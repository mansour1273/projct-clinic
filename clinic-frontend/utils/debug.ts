// ابزارهای دیباگ برای بررسی ارتباط با بک‌اند
export class DebugLogger {
  static async testBackendConnection() {
    const tests = [
      { name: 'پزشکان', url: 'http://localhost:8000/api/doctors/' },
      { name: 'بیماران', url: 'http://localhost:8000/api/patients/' },
      { name: 'بیمه پایه', url: 'http://localhost:8000/api/insurance/bases/' },
      { name: 'بیمه تکمیلی', url: 'http://localhost:8000/api/insurance/supplementaries/' }
    ]

    console.group('🔍 تست ارتباط با بک‌اند')
    
    for (const test of tests) {
      try {
        console.log(`🔄 در حال تست ${test.name}...`)
        const response = await fetch(test.url)
        const result = await response.text()
        
        if (response.ok) {
          console.log(`✅ ${test.name}: موفق`, JSON.parse(result))
        } else {
          console.error(`❌ ${test.name}: خطا ${response.status}`, result)
        }
      } catch (error) {
        console.error(`🚫 ${test.name}: خطای شبکه`, error)
      }
    }
    
    console.groupEnd()
  }

  static logApiCall(method: string, url: string, data?: any, response?: any, error?: any) {
    console.group(`🌐 API Call: ${method} ${url}`)
    console.log('📤 ارسال داده:', data)
    console.log('📥 پاسخ:', response)
    if (error) console.error('💥 خطا:', error)
    console.groupEnd()
  }
}