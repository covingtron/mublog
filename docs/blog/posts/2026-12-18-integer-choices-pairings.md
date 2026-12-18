---
date: 2026-12-18
slug: integer-choices-pairings
---

# Pair Names, Values, and Labels of Django IntegerChoices

Spamhammer talks to a mail server over a handful of TLS ports. Each has a Python name, a
database value, and a human-readable label:

```python
from django.db.models import IntegerChoices


class Port(IntegerChoices):
    HTTPS = 443, 'HTTP over TLS'
    IMAPS = 993, 'IMAP over TLS'
    MANAGESIEVE = 4190, 'ManageSieve with STARTTLS'
    SUBMISSION = 587, 'SMTP message submission with STARTTLS'
```

Members are `int` subclasses, looked up by value with `()` or by name with `[]`:

```python
>>> Port.IMAPS.name
'IMAPS'
>>> int(Port.IMAPS)  # or Port.IMAPS.value
993
>>> Port.IMAPS.label
'IMAP over TLS'
>>> Port(4190).name
'MANAGESIEVE'
>>> int(Port['SUBMISSION'])
587
```

Django adds `names`, `values`, `labels`, and `choices` to the class. `choices` already pairs
values with labels; `zip` covers the other five pairings:

```python
>>> list(zip(Port.names, Port.values))
[('HTTPS', 443), ('IMAPS', 993), ('MANAGESIEVE', 4190), ('SUBMISSION', 587)]
>>> list(zip(Port.names, Port.labels))
[('HTTPS', 'HTTP over TLS'), ('IMAPS', 'IMAP over TLS'), ('MANAGESIEVE', 'ManageSieve with STARTTLS'), ('SUBMISSION', 'SMTP message submission with STARTTLS')]
>>> list(zip(Port.values, Port.names))
[(443, 'HTTPS'), (993, 'IMAPS'), (4190, 'MANAGESIEVE'), (587, 'SUBMISSION')]
>>> Port.choices
[(443, 'HTTP over TLS'), (993, 'IMAP over TLS'), (4190, 'ManageSieve with STARTTLS'), (587, 'SMTP message submission with STARTTLS')]
>>> list(zip(Port.labels, Port.names))
[('HTTP over TLS', 'HTTPS'), ('IMAP over TLS', 'IMAPS'), ('ManageSieve with STARTTLS', 'MANAGESIEVE'), ('SMTP message submission with STARTTLS', 'SUBMISSION')]
>>> list(zip(Port.labels, Port.values))
[('HTTP over TLS', 443), ('IMAP over TLS', 993), ('ManageSieve with STARTTLS', 4190), ('SMTP message submission with STARTTLS', 587)]
```

Wrap any of these in `dict()` for lookups instead of `list()`.

A third element does not become another attribute. Django peels off a trailing string as
the label and passes everything before it to the data type's constructor, so this calls
`int(993, 'imaps')` while defining the class:

```python
>>> class Port(IntegerChoices):
...     IMAPS = 993, 'imaps', 'IMAP over TLS'
...
TypeError: 'str' object cannot be interpreted as an integer
```

That works for
[`MoonLandings`](https://docs.djangoproject.com/en/6.1/ref/models/fields/#enumeration-types),
whose `date` constructor takes year, month, and day, but not for `int` or `str`.

Outputs are from Django 6.1.4 on Python 3.13.18.
