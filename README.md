# pccleaner

Чистит temp, кэши и корзину одной командой. Показывает, сколько освободит, прежде чем удалять.

## Установка

```bash
pip install git+https://github.com/ТВОЙ_НИК/pccleaner
```

## Использование

```bash
pccleaner --dry-run   # посмотреть, что будет удалено
pccleaner             # спросит подтверждение
pccleaner -y          # без вопросов
```

Работает на Windows, Linux и macOS. По умолчанию **всегда спрашивает подтверждение** и умеет `--dry-run`.

## Что чистит

- Системный temp
- Кэши (Windows: INetCache, Linux: ~/.cache, macOS: ~/Library/Caches)
- Корзину

## Лицензия

MIT
