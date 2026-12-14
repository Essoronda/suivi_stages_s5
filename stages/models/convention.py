from django.db import models
from django.db.models import Max
from django.utils import timezone

from .stage import Stage


class Convention(models.Model):
    """La convention établie pour un stage, et pour lui seul."""

    stage = models.OneToOneField(
        Stage, on_delete=models.PROTECT, related_name="convention"
    )
    numero = models.CharField(max_length=13, unique=True, editable=False)
    date_signature = models.DateField("date de signature", null=True, blank=True)

    class Meta:
        ordering = ["-numero"]
        verbose_name = "convention"
        verbose_name_plural = "conventions"

    def __str__(self):
        return self.numero

    @classmethod
    def prochain_numero(cls) -> str:
        """Le numéro que recevra la prochaine convention, sans en créer aucune."""
        annee = timezone.localdate().year
        dernier = cls.objects.filter(
            numero__startswith=f"CONV-{annee}-"
        ).aggregate(Max("numero"))["numero__max"]
        # On repart du plus grand numéro, pas du nombre de conventions :
        # une convention supprimée ne doit pas laisser son numéro rejouer.
        suivant = int(dernier[-3:]) + 1 if dernier else 1
        return f"CONV-{annee}-{suivant:03d}"

    def save(self, *args, **kwargs):
        # Le numéro est attribué une seule fois : à la création, jamais saisi,
        # et jamais recalculé quand on réenregistre la convention.
        if self.pk is None and not self.numero:
            self.numero = self.prochain_numero()
        super().save(*args, **kwargs)
