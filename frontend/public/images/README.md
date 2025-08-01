# Adicionando a Logo do MTI

## Como adicionar a logo real:

1. **Coloque a imagem `mti.png` neste diretório:**
   ```
   frontend/public/images/mti.png
   ```

2. **Atualize o componente Logo.tsx** para usar a imagem real:

```tsx
// Em frontend/src/components/ui/Logo.tsx
// Substitua o placeholder por:

<img 
  src="/images/mti.png" 
  alt="Logo MTI" 
  className={`${sizeClasses[size]} object-contain`}
/>
```

3. **Reinicie o frontend** para aplicar as mudanças:
   ```bash
   docker restart ia_frontend_dev
   ```

## Estrutura de arquivos:
```
frontend/
├── public/
│   └── images/
│       ├── mti.png          # ← Adicione a logo aqui
│       └── README.md        # Este arquivo
└── src/
    └── components/
        └── ui/
            └── Logo.tsx      # Componente da logo
```

## Características da logo:
- ✅ **Login Page**: Logo grande e centralizada
- ✅ **Chat Header**: Logo compacta com texto
- ✅ **Responsiva**: Adapta-se a diferentes tamanhos
- ✅ **Profissional**: Design consistente com a identidade do MTI 