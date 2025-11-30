// app/doctors/page.tsx - فقط بخش فرم (کپی کن و جایگزین کن)
'use client';
import { useState, useEffect } from 'react';

export default function DoctorsPage() {
  const [doctors, setDoctors] = useState<any[]>([]);
  const [specialties, setSpecialties] = useState<any[]>([]);
  const [newSpecialty, setNewSpecialty] = useState('');
  
  // همه فیلدها کاملاً خالی و بدون پیش‌فرض
  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    specialty: '',
    phone: '',
    address: ''
  });

  useEffect(() => {
    fetchDoctors();
    fetchSpecialties();
  }, []);

  const fetchDoctors = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/doctors/');
      const data = await res.json();
      setDoctors(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("خطا در دریافت پزشکان");
    }
  };

  const fetchSpecialties = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/specialties/');
      const data = await res.json();
      setSpecialties(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("خطا در دریافت تخصص‌ها");
      setSpecialties([]);
    }
  };

  const addNewSpecialty = async () => {
    const name = newSpecialty.trim();
    if (!name) return;

    try {
      const res = await fetch('http://localhost:8000/api/specialties/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name })
      });
      const result = await res.json();

      setSpecialties(prev => {
        const list = Array.isArray(prev) ? prev : [];
        if (list.some(s => s.name === result.name)) return list;
        return [...list, result];
      });

      if (result.id) {
        setForm(prev => ({ ...prev, specialty: result.id.toString() }));
      }

      setNewSpecialty('');
      alert(result.id ? 'تخصص جدید اضافه شد!' : 'تخصص قبلاً وجود داشت و انتخاب شد');
    } catch (err) {
      alert('خطا در اضافه کردن تخصص');
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!form.first_name.trim() || !form.last_name.trim()) {
      alert('نام و نام خانوادگی الزامی است');
      return;
    }
    if (!form.specialty) {
      alert('لطفاً یک تخصص انتخاب کنید');
      return;
    }

    try {
      const res = await fetch('http://localhost:8000/api/doctors/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          first_name: form.first_name.trim(),
          last_name: form.last_name.trim(),
          specialty_id: parseInt(form.specialty),
          phone: form.phone.trim() || null,        // اختیاری
          address: form.address.trim() || null     // اختیاری
        })
      });

      if (res.ok) {
        alert('دکتر با موفقیت ثبت شد!');
        // فرم رو کاملاً خالی کن
        setForm({
          first_name: '',
          last_name: '',
          specialty: '',
          phone: '',
          address: ''
        });
        fetchDoctors();
      } else {
        alert('خطا در ثبت دکتر');
      }
    } catch (err) {
      alert('خطا در ارتباط با سرور');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('آیا از حذف این پزشک مطمئن هستید؟')) return;
    await fetch(`http://localhost:8000/api/doctors/${id}`, { method: 'DELETE' });
    fetchDoctors();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 to-cyan-100 p-8" dir="rtl">
      <div className="max-w-5xl mx-auto">
        <h1 className="text-5xl font-bold text-teal-800 mb-12 text-center">
          مدیریت پزشکان کلینیک آریا
        </h1>

        {/* فرم ثبت پزشک جدید */}
        <div className="bg-white rounded-3xl shadow-2xl p-10 mb-12">
          <h2 className="text-3xl font-bold text-teal-900 mb-8 text-center">ثبت پزشک جدید</h2>
          <form onSubmit={handleSubmit} className="space-y-8">

            {/* نام و نام خانوادگی */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <input 
                required 
                placeholder="نام پزشک" 
                value={form.first_name}
                onChange={e => setForm({ ...form, first_name: e.target.value })}
                className="p-4 text-lg border-2 border-teal-200 rounded-xl focus:border-teal-600 outline-none" 
              />
              <input 
                required 
                placeholder="نام خانوادگی پزشک" 
                value={form.last_name}
                onChange={e => setForm({ ...form, last_name: e.target.value })}
                className="p-4 text-lg border-2 border-teal-200 rounded-xl focus:border-teal-600 outline-none" 
              />
            </div>

            {/* تخصص */}
            <div className="bg-teal-50 p-8 rounded-2xl border-2 border-teal-200">
              <label className="block text-xl font-bold text-teal-800 mb-4">تخصص پزشک</label>
              <select 
                required
                value={form.specialty} 
                onChange={e => setForm({ ...form, specialty: e.target.value })}
                className="w-full p-4 text-lg border-2 border-teal-300 rounded-xl focus:border-teal-600 outline-none mb-4"
              >
                <option value="">انتخاب تخصص</option>
                {specialties.map(s => (
                  <option key={s.id} value={s.id}>{s.name}</option>
                ))}
              </select>

              <div className="flex gap-4">
                <input 
                  placeholder="تخصص جدید اضافه کنید (مثلاً: ارتوپد، مغز و اعصاب...)"
                  value={newSpecialty} 
                  onChange={e => setNewSpecialty(e.target.value)}
                  className="flex-1 p-4 border-2 border-dashed border-teal-400 rounded-xl text-lg" 
                />
                <button type="button" onClick={addNewSpecialty}
                  className="bg-teal-600 hover:bg-teal-700 text-white px-10 py-4 rounded-xl font-bold text-lg transition">
                  اضافه کن
                </button>
              </div>
            </div>

            {/* تلفن و آدرس - اختیاری */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <input 
                placeholder="شماره تماس (اختیاری)" 
                value={form.phone}
                onChange={e => setForm({ ...form, phone: e.target.value })}
                className="p-4 text-lg border-2 border-teal-200 rounded-xl focus:border-teal-600 outline-none" 
              />
              <input 
                placeholder="آدرس مطب (اختیاری)" 
                value={form.address}
                onChange={e => setForm({ ...form, address: e.target.value })}
                className="p-4 text-lg border-2 border-teal-200 rounded-xl focus:border-teal-600 outline-none" 
              />
            </div>

            <button type="submit"
              className="w-full bg-gradient-to-r from-teal-600 to-cyan-600 text-white py-5 rounded-2xl font-bold text-2xl hover:shadow-2xl transition transform hover:scale-105">
              ثبت پزشک در کلینیک
            </button>
          </form>
        </div>

        {/* لیست پزشکان */}
        <div className="bg-white rounded-3xl shadow-2xl p-10">
          <h2 className="text-3xl font-bold text-teal-800 mb-8 text-center">لیست پزشکان</h2>
          {doctors.length === 0 ? (
            <p className="text-center text-gray-500 py-16 text-xl">هنوز هیچ پزشکی ثبت نشده است</p>
          ) : (
            <div className="space-y-6">
              {doctors.map(doc => (
                <div key={doc.id} className="bg-gradient-to-r from-teal-50 to-cyan-50 p-8 rounded-2xl border-2 border-teal-200 flex justify-between items-center">
                  <div>
                    <h3 className="text-2xl font-bold text-teal-900">
                      دکتر {doc.first_name} {doc.last_name}
                    </h3>
                    <p className="text-lg text-teal-700 mt-1">تخصص: {doc.specialty_name || 'نامشخص'}</p>
                    {doc.phone && <p className="text-gray-700">تلفن: {doc.phone}</p>}
                    {doc.address && <p className="text-gray-600 text-sm mt-2">{doc.address}</p>}
                  </div>
                  <button onClick={() => handleDelete(doc.id)}
                    className="bg-red-500 hover:bg-red-600 text-white px-8 py-4 rounded-xl font-bold text-lg transition">
                    حذف
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}