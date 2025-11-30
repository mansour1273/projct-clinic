import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

interface CardProps {
  children: React.ReactNode
  className?: string
}

export const Card: React.FC<CardProps> = ({ children, className }) => {
  return (
    <div className={twMerge(clsx(
      'bg-white rounded-xl shadow-sm border border-gray-200 p-6',
      className
    ))}>
      {children}
    </div>
  )
}