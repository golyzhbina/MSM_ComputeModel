from msm_lib.velocity_model.VelocityModel import VelocityModel
import eikonalfm
from .EikonalSolve import EikonalSolve


class EikonalSolveGetter:
    """Решение уравнения Эйконала методом fast marching."""

    @staticmethod
    def get_eikonal_solve(model: VelocityModel, source: int) -> EikonalSolve:
        """
        Вычисляет поле времени пробега от точечного источника.

        Использует factored fast marching (eikonalfm) на 2D скоростном поле.
        Глубина источника задаётся относительно максимальной глубины модели.

        Args:
            model: 2D скоростная модель.
            source: Глубина источника, м (отрицательная, от поверхности).

        Returns:
            EikonalSolve с полем времён пробега.
        """
        depth = (int(round((source - model.m_max_depth) / model.m_step, 0)), 0)
        times = eikonalfm.factored_fast_marching(model.m_field, depth, (model.m_step, model.m_step), 2)
        distance = eikonalfm.distance(times.shape, x_s=depth, dx=(model.m_step, model.m_step), indexing="ij")
        return EikonalSolve(times * distance)
