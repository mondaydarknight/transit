from datetime import datetime

from backend.infrastructure.persistence.models.schemas.vehicle_schedule_leg import (
    VehicleScheduleLeg,
)


class VehicleScheduleLegModel:
    async def insert(self, leg: VehicleScheduleLeg) -> None:
        inserted = await VehicleScheduleLeg.insert(leg).returning(
            VehicleScheduleLeg.id,
            VehicleScheduleLeg.created_at,
            VehicleScheduleLeg.updated_at,
        )
        leg.id = inserted[0]["id"]
        leg.created_at = inserted[0]["created_at"]
        leg.updated_at = inserted[0]["updated_at"]

    async def delete_by_schedule_id(self, vehicle_schedule_id: int) -> None:
        await VehicleScheduleLeg.delete().where(
            VehicleScheduleLeg.vehicle_schedule_id == vehicle_schedule_id
        )

    async def list_by_schedule_ids(
        self, vehicle_schedule_ids: list[int]
    ) -> list[VehicleScheduleLeg]:
        if not vehicle_schedule_ids:
            return []
        return await VehicleScheduleLeg.objects().where(
            VehicleScheduleLeg.vehicle_schedule_id.is_in(vehicle_schedule_ids)
        ).order_by(VehicleScheduleLeg.vehicle_schedule_id, VehicleScheduleLeg.id)

    async def list_overlapping(
        self,
        block_ids: list[int],
        init_departed_at: datetime,
        final_arrived_at: datetime,
        exclude_vehicle_schedule_id: int | None = None,
    ) -> list[VehicleScheduleLeg]:
        if not block_ids:
            return []
        query = VehicleScheduleLeg.objects().where(
            VehicleScheduleLeg.block_id.is_in(block_ids)
        ).where(
            VehicleScheduleLeg.departed_at < final_arrived_at
        ).where(
            VehicleScheduleLeg.arrived_at > init_departed_at
        )
        if exclude_vehicle_schedule_id is not None:
            query = query.where(
                VehicleScheduleLeg.vehicle_schedule_id != exclude_vehicle_schedule_id
            )
        return await query.order_by(
            VehicleScheduleLeg.vehicle_schedule_id, VehicleScheduleLeg.id
        )

