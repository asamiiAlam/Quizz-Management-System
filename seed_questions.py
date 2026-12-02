from django.db import transaction
from Api.models import Category, SingleChoiceQuestion, MultipleChoiceQuestion, TrueFalseQuestion

# Each option-based row: question, A, B, C, D, correct answer(s).
DATA = {
    'Python': {
        'single': [
            ('Which keyword defines a function?', 'func', 'def', 'function', 'define', 'B'),
            ('Which data type is immutable?', 'List', 'Dict', 'Set', 'Tuple', 'D'),
            ('What is len([1, 2, 3])?', '2', '3', '4', 'Error', 'B'),
            ('Which keyword catches exceptions?', 'except', 'catch', 'error', 'handle', 'A'),
            ('Which keyword produces generator values?', 'return', 'print', 'yield', 'break', 'C'),
        ],
        'multiple': [
            ('Which are built-in Python data types?', 'List', 'Tuple', 'ArrayList', 'Dictionary', ['A', 'B', 'D']),
            ('Which data types are mutable?', 'List', 'Tuple', 'Set', 'Dictionary', ['A', 'C', 'D']),
            ('Which are loop control keywords?', 'break', 'continue', 'switch', 'goto', ['A', 'B']),
            ('Which are Python logical operators?', 'and', 'or', 'not', 'xor', ['A', 'B', 'C']),
            ('Which keywords are used in exception handling?', 'try', 'except', 'finally', 'switch', ['A', 'B', 'C']),
        ],
        'tf': [
            ('Python is case-sensitive.', True),
            ('Python lists are immutable.', False),
            ('Dictionaries store key-value pairs.', True),
            ('Python supports multiple inheritance.', True),
            ('The break keyword skips only the current iteration.', False),
        ],
    },
    'Django': {
        'single': [
            ('Which command creates a Django app?', 'startproject', 'startapp', 'createapp', 'newapp', 'B'),
            ('Which file usually defines models?', 'views.py', 'urls.py', 'models.py', 'admin.py', 'C'),
            ('Which field represents a many-to-one relationship?', 'ForeignKey', 'ManyToManyField', 'OneToOneField', 'CharField', 'A'),
            ('Which command applies migrations?', 'makemigrations', 'migrate', 'runserver', 'shell', 'B'),
            ('Which DRF generic view supports listing and creation?', 'CreateAPIView', 'RetrieveAPIView', 'ListCreateAPIView', 'UpdateAPIView', 'C'),
        ],
        'multiple': [
            ('Which are valid Django model fields?', 'CharField', 'EmailField', 'StringField', 'DateTimeField', ['A', 'B', 'D']),
            ('Which are Django ORM methods?', 'filter', 'get', 'selectAll', 'exclude', ['A', 'B', 'D']),
            ('Which are built-in DRF permissions?', 'AllowAny', 'IsAuthenticated', 'IsAdminUser', 'IsEmployee', ['A', 'B', 'C']),
            ('Which methods optimize related-object retrieval?', 'select_related', 'prefetch_related', 'fetch_related', 'join_related', ['A', 'B']),
            ('Which are Django relationship fields?', 'ForeignKey', 'ManyToManyField', 'OneToOneField', 'ManyToOneField', ['A', 'B', 'C']),
        ],
        'tf': [
            ('Django follows the MVT architecture.', True),
            ('Abstract models create their own database tables.', False),
            ('Django provides a built-in admin interface.', True),
            ('Default ModelSerializer automatically hashes passwords.', False),
            ('ManyToManyField supports relationships on both sides.', True),
        ],
    },
    'SQL': {
        'single': [
            ('Which command retrieves data?', 'INSERT', 'SELECT', 'UPDATE', 'DELETE', 'B'),
            ('Which clause filters individual rows?', 'ORDER BY', 'GROUP BY', 'WHERE', 'HAVING', 'C'),
            ('Which function counts rows when used with *?', 'SUM', 'AVG', 'MAX', 'COUNT', 'D'),
            ('Which join returns only matching rows?', 'LEFT JOIN', 'INNER JOIN', 'FULL JOIN', 'CROSS JOIN', 'B'),
            ('Which clause filters grouped results?', 'WHERE', 'SELECT', 'HAVING', 'ORDER BY', 'C'),
        ],
        'multiple': [
            ('Which are SQL aggregate functions?', 'SUM', 'AVG', 'COUNT', 'WHERE', ['A', 'B', 'C']),
            ('Which are SQL join types?', 'INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'TOP JOIN', ['A', 'B', 'C']),
            ('Which are SQL constraints?', 'PRIMARY KEY', 'FOREIGN KEY', 'UNIQUE', 'ORDER BY', ['A', 'B', 'C']),
            ('Which are DDL commands?', 'CREATE', 'ALTER', 'DROP', 'SELECT', ['A', 'B', 'C']),
            ('Which are SQL logical operators?', 'AND', 'OR', 'NOT', 'PRINT', ['A', 'B', 'C']),
        ],
        'tf': [
            ('Primary keys must contain unique values.', True),
            ('DELETE removes the table structure.', False),
            ('ORDER BY sorts query results.', True),
            ('WHERE can directly filter aggregate results such as COUNT(*) in the same query block.', False),
            ('A table can contain multiple foreign keys.', True),
        ],
    },
}

# Skip exact existing question texts within the same category and model.
# Use a transaction so a failed insertion does not leave partial seed data.
with transaction.atomic():
    created_count = 0
    for name, groups in DATA.items():
        category, _ = Category.objects.get_or_create(name=name)
        for kind, model in [('single', SingleChoiceQuestion), ('multiple', MultipleChoiceQuestion), ('tf', TrueFalseQuestion)]:
            for row in groups[kind]:
                defaults = {'difficulty': 'Medium' if kind == 'multiple' else 'Easy', 'marks': 2 if kind == 'multiple' else 1}
                if kind == 'tf':
                    defaults['correct_answer'] = row[1]
                else:
                    defaults.update(zip(('option_a', 'option_b', 'option_c', 'option_d'), row[1:5]))
                    defaults['correct_answers' if kind == 'multiple' else 'correct_answer'] = row[5]
                if not model.objects.filter(category=category, text=row[0]).exists():
                    question = model(category=category, text=row[0], **defaults)
                    question.full_clean()
                    question.save()
                    created_count += 1

print(f'Question bank populated successfully! Added {created_count} new questions.')
