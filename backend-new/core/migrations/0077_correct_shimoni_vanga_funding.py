from decimal import Decimal

from django.db import migrations


def correct_funding(apps, schema_editor):
    Project = apps.get_model('core', 'TreeProject')
    projects = Project.objects.using(schema_editor.connection.alias).filter(
        name='Shimoni–Vanga Mangrove Restoration & Coastal Resilience Project',
        organization_name='OKOA YOUTH SELF HELP GROUP',
        target_trees=50000,
        tree_price=Decimal('1.00'),
        funding_goal=Decimal('30000.00'),
        total_budget=Decimal('30000.00'),
    )
    for project in projects:
        species = project.tree_species or []
        if not all(isinstance(row, dict) for row in species):
            continue
        try:
            value = sum(
                int(row.get('target') or 0) * Decimal(str(row.get('price') if row.get('price') is not None else project.tree_price))
                for row in species
            )
        except (ValueError, TypeError, ArithmeticError):
            continue
        if value == Decimal('50000.00'):
            projects.filter(pk=project.pk).update(
                funding_goal=value, total_budget=value
            )


class Migration(migrations.Migration):
    dependencies = [('core', '0076_disaster_client_report_id')]
    operations = [migrations.RunPython(correct_funding, migrations.RunPython.noop)]
