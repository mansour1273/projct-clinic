'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Plus, Edit, Trash2, Save, X } from 'lucide-react'

interface InsuranceSupp {
  id: string
  name: string
  short_name: string | null
  default_franchise: number
  active: boolean
}

export default function InsuranceManagement() {
  const [supps, setSupps] = useState<InsuranceSupp[]>([])
  const [editingId, setEditingId] = useState<number | null>(null)
  const [form, setForm] = useState({ name: '', short_name: '', default_franchise: '10' })
  const [isAdding, setIsAdding] = useState(false)

  const loadSupps = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/insurance/supplementaries/')
      if (res.ok) {
        const data = await res.json()
        setSupps(data)
      }
    } catch (err) {
      alert('خطا در دریافت لیست بیمه‌ها')
    }
  }

  const handleAdd = async () => {
    if (!form.name.trim()) return alert('نام بیمه الزامی است')

    try {
      const res = await fetch('http://localhost:8000/api/insurance/supplementaries/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: form.name.trim(),
          short_name: form.short_name.trim() || null,
          default_franchise: parseFloat(form.default_franchise) || 0
        })
      })

      if (res.ok) {
        setForm({ name: '', short_name: '', default_franchise: '10' })
        setIsAdding(false)
        loadSupps()
      } else {
        const err = await res.text()
        alert('خطا در افزودن بیمه: ' + err)
      }
    } catch {
      alert('خطا در ارتباط با سرور')
    }
  }

  const handleUpdate = async (id: number) => {
    const item = supps.find(s => s.id === id)!
    try {
      const res = await fetch(`http://localhost:8000/api/insurance/supplementaries/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: item.name,
          short_name: item.short_name,
          default_franchise: item.default_franchise
        })
      })

      if (res.ok) {
        setEditingId(null)
        loadSupps()
      } else {
        alert('خطا در ویرایش')
      }
    } catch {
      alert('خطا در ارتباط با سرور')
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('مطمئنی می‌خوای این بیمه تکمیلی رو غیرفعال کنی؟')) return

    try {
      const res = await fetch(`http://localhost:8000/api/insurance/supplementaries/${id}`, { method: 'DELETE' })
      if (res.ok) {
        loadSupps()
      } else {
        alert('خطا در غیرفعال کردن')
      }
    } catch {
      alert('خطا در ارتباط با سرور')
    }
  }

  const startEdit = (id: number) => {
    setEditingId(id)
  }

  const cancelEdit = () => {
    setEditingId(null)
    setIsAdding(false)
  }

  useEffect(() => {
    loadSupps()
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">مدیریت بیمه‌های تکمیلی</h1>
          <p className="text-gray-600">اضافه کردن، ویرایش و غیرفعال کردن بیمه‌های تکمیلی</p>
        </div>

        <Card className="mb-6">
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-semibold">لیست بیمه‌های تکمیلی</h2>
              <Button onClick={() => setIsAdding(true)} className="flex items-center gap-2">
                <Plus className="w-4 h-4" />
                اضافه کردن بیمه جدید
              </Button>
            </div>

            {/* فرم اضافه کردن بیمه جدید */}
            {isAdding && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <input
                    type="text"
                    placeholder="نام بیمه (مثلاً کوثر)"
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  <input
                    type="text"
                    placeholder="نام کوتاه (اختیاری)"
                    value={form.short_name}
                    onChange={(e) => setForm({ ...form, short_name: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  <input
                    type="number"
                    placeholder="درصد فرانشیز پیش‌فرض"
                    value={form.default_franchise}
                    onChange={(e) => setForm({ ...form, default_franchise: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                <div className="flex gap-3">
                  <Button size="sm" onClick={handleAdd}>ذخیره بیمه جدید</Button>
                  <Button size="sm" variant="secondary" onClick={cancelEdit}>انصراف</Button>
                </div>
              </div>
            )}

            {/* لیست بیمه‌ها */}
            <div className="space-y-4">
              {supps.length === 0 ? (
                <p className="text-center text-gray-500 py-12">هنوز بیمه تکمیلی اضافه نشده است</p>
              ) : (
                supps.map(item => (
                  <div key={item.id} className="flex items-center justify-between p-5 bg-white border border-gray-200 rounded-lg hover:shadow-md transition">
                    <div className="flex-1">
                      {editingId === item.id ? (
                        <input
                          type="text"
                          value={item.name}
                          onChange={(e) => {
                            setSupps(prev => prev.map(s => s.id === item.id ? { ...s, name: e.target.value } : s))
                          }}
                          className="text-lg font-semibold px-3 py-1 border border-blue-400 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                      ) : (
                        <div>
                          <span className="text-lg font-semibold">{item.name}</span>
                          {item.short_name && <span className="text-sm text-gray-600 mr-3">({item.short_name})</span>}
                          <span className="text-sm text-gray-500">– {item.default_franchise}% فرانشیز</span>
                        </div>
                      )}
                    </div>

                    <div className="flex items-center gap-2">
                      {editingId === item.id ? (
                        <>
                          <Button size="sm" onClick={() => handleUpdate(item.id)}>
                            <Save className="w-4 h-4" />
                          </Button>
                          <Button size="sm" variant="secondary" onClick={cancelEdit}>
                            <X className="w-4 h-4" />
                          </Button>
                        </>
                      ) : (
                        <>
                          <Button size="sm" variant="secondary" onClick={() => startEdit(item.id)}>
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button size="sm" variant="destructive" onClick={() => handleDelete(item.id)}>
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </Card>

        <div className="text-center mt-8">
          <Button variant="outline" onClick={() => window.location.href = '/patients/new'}>
            بازگشت به ثبت بیمار جدید
          </Button>
        </div>
      </div>
    </div>
  )
}