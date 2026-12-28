import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "cn"
import { Slot } from "radix-ui"

// Adaptado al prototipo: botones grandes, borde de 2 px y texto a la izquierda.
// Al desactivarse no se aclaran, para que se lean los colores de acierto y error.
const buttonVariants = cva(
  "inline-flex min-h-12 items-center gap-3 rounded-[10px] border-2 px-4 py-3 text-start text-[17px] leading-[1.35] font-semibold focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-ring disabled:cursor-default",
  {
    variants: {
      variant: {
        default: "justify-center border-primary bg-primary text-center text-primary-foreground",
        outline: "border-border bg-background text-foreground enabled:hover:border-foreground",
        tarjeta: "border-border bg-card text-foreground enabled:hover:border-foreground",
        cabecera: "border-tinta bg-transparent text-tinta",
      },
    },
    defaultVariants: { variant: "outline" },
  }
)

function Button({
  className,
  variant,
  asChild = false,
  type = "button",
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot.Root : "button"

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      type={type}
      className={cn(buttonVariants({ variant, className }))}
      {...props}
    />
  )
}

export { Button, buttonVariants }
