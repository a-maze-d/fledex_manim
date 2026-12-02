# Copyright 2026, Matthias Reik <fledex@reik.org>
#
# SPDX-License-Identifier: Apache-2.0

"""A looping school-bus LED delivery animation for Manim Community Edition."""

import numpy as np

from manim import *


# Tunable animation parameters.
NUM_CHUNKS = 10
LEDS_PER_CHUNK = 3
CHUNK_COLORS = [RED, GREEN, BLUE]
NUM_STOPS = 9
LED_SPACING = 0.19
HOUSE_CLEARANCE = 0.45


class StopSign(VGroup):
    """A small bus-stop marker with animated on and off states."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.off_color = GRAY_D

        pole = Line(DOWN * 0.55, UP * 0.12, color=GRAY_C, stroke_width=5)
        foot = Line(LEFT * 0.16 + DOWN * 0.55, RIGHT * 0.16 + DOWN * 0.55,
                    color=GRAY_C, stroke_width=5)
        self.glow = Circle(radius=0.31, stroke_opacity=0, fill_opacity=0).shift(UP * 0.27)
        self.board = RoundedRectangle(
            width=0.48,
            height=0.36,
            corner_radius=0.07,
            color=self.off_color,
            fill_color=self.off_color,
            fill_opacity=0.9,
            stroke_width=2,
        ).shift(UP * 0.27)
        self.add(pole, foot, self.glow, self.board)

    def light_animation(self):
        """Return an animation that makes this stop glow white."""
        return AnimationGroup(
            self.glow.animate.set_fill(WHITE, opacity=0.24).set_stroke(
                WHITE, width=2, opacity=0.18
            ),
            self.board.animate.set_fill(WHITE, opacity=1).set_stroke(
                WHITE, width=2, opacity=1
            ),
            lag_ratio=0,
        )

    def unlight_animation(self):
        """Return an animation that restores this stop's dim state."""
        return AnimationGroup(
            self.glow.animate.set_fill(WHITE, opacity=0).set_stroke(
                WHITE, width=2, opacity=0
            ),
            self.board.animate.set_fill(self.off_color, opacity=0.9).set_stroke(
                self.off_color, width=2, opacity=1
            ),
            lag_ratio=0,
        )


class BusLedScene(Scene):
    """Deliver RGB LED chunks, then revisit each stop to switch it off."""

    def construct(self):
        # Static scenery: a winding road, house, and nine initially dim stops.
        self.road = self._make_road()
        self.house = self._make_house()
        self.house_load_point = np.array([-4.52, 1.92, 0.0])

        # The bus approaches the house from below; stops occupy the downstream
        # visible portion of the extended road.
        self.bus_home_alpha = 0.22
        self.bus_home = self.road.point_from_proportion(self.bus_home_alpha)
        self.stop_alphas = np.linspace(0.34, 0.80, NUM_STOPS)
        self.stops = VGroup(*[
            StopSign().move_to(
                self.road.point_from_proportion(float(alpha)) + UP * 0.72
            )
            for alpha in self.stop_alphas
        ])

        self.add(self.road, self.house, self.stops)

        # The bus begins at the road's off-screen top-left endpoint.
        self.bus = self._make_bus()
        self.bus_entry = self.road.point_from_proportion(0)
        self.bus.move_to(self.bus_entry)
        self._assert_layout_clearances()
        self.add(self.bus)
        self.loaded_chunks = []

        self.cycle_A()
        self.cycle_B()

    # ------------------------------------------------------------------
    # Scene-building helpers

    def _make_house(self):
        body = Square(side_length=1.45, color=MAROON_E, fill_color=MAROON_E,
                      fill_opacity=1).move_to([-5.25, 2.08, 0])
        roof = Polygon(
            [-6.08, 2.76, 0],
            [-4.42, 2.76, 0],
            [-5.25, 3.52, 0],
            color=RED_E,
            fill_color=RED_E,
            fill_opacity=1,
        )
        door = Rectangle(width=0.38, height=0.7, color=GRAY_E,
                         fill_color=GRAY_E, fill_opacity=1).move_to([-5.02, 1.71, 0])
        window = Square(side_length=0.34, color=WHITE, fill_color=BLUE_D,
                        fill_opacity=1).move_to([-5.53, 2.23, 0])
        window_cross = VGroup(
            Line(window.get_left(), window.get_right(), color=WHITE, stroke_width=2),
            Line(window.get_top(), window.get_bottom(), color=WHITE, stroke_width=2),
        )
        label = Text("RPI", font_size=24, color=WHITE).move_to(
            body.get_center() + RIGHT * 0.20 + UP * 0.35
        ).set_z_index(2)
        return VGroup(body, roof, door, window, window_cross, label)

    def _make_road(self):
        # The VMobject itself is both the visible road and the bus's master path.
        guide_points = [
            [-9.0, -3.8, 0],
            [-6.8, -2.0, 0],
            [-5.4, -0.5, 0],
            [-4.3, 0.25, 0],
            [-3.2, 0.05, 0],
            [-2.1, -0.45, 0],
            [-0.8, -0.2, 0],
            [0.45, 0.4, 0],
            [1.70, 0.0, 0],
            [2.55, -0.70, 0],
            [3.10, -1.62, 0],
            [4.20, -2.28, 0],
            [5.75, -2.72, 0],
            [6.9, -3.6, 0],
            [8.4, -4.8, 0],
        ]
        road = VMobject()
        road.set_points_smoothly([np.array(point) for point in guide_points])
        road.set_stroke(GRAY_D, width=32, opacity=0.95)
        return road

    def _assert_layout_clearances(self):
        """Verify the road, parked bus, and downstream stops clear the house."""
        house_min = self.house.get_corner(DL) - HOUSE_CLEARANCE * (RIGHT + UP)
        house_max = self.house.get_corner(UR) + HOUSE_CLEARANCE * (RIGHT + UP)

        def intersects_house(mobject):
            lower = mobject.get_corner(DL)
            upper = mobject.get_corner(UR)
            return not (
                upper[0] < house_min[0]
                or lower[0] > house_max[0]
                or upper[1] < house_min[1]
                or lower[1] > house_max[1]
            )

        for alpha in np.linspace(0.0, 1.0, 401):
            point = self.road.point_from_proportion(float(alpha))
            assert not (
                house_min[0] <= point[0] <= house_max[0]
                and house_min[1] <= point[1] <= house_max[1]
            ), "Road enters the house clearance area"

        self.bus.move_to(self.bus_home)
        assert not intersects_house(self.bus), "Parked bus overlaps the house"
        self.bus.move_to(self.bus_entry)

        for stop, stop_alpha in zip(self.stops, self.stop_alphas):
            assert stop_alpha > self.bus_home_alpha, "Stop is not downstream"
            assert not intersects_house(stop), "Stop overlaps the house"
            lower = stop.get_corner(DL)
            upper = stop.get_corner(UR)
            assert (
                lower[0] >= -config.frame_x_radius
                and upper[0] <= config.frame_x_radius
                and lower[1] >= -config.frame_y_radius
                and upper[1] <= config.frame_y_radius
            ), "Stop falls outside the frame"

    def _make_bus(self):
        body = RoundedRectangle(
            width=3.0,
            height=1.22,
            corner_radius=0.24,
            color=YELLOW,
            fill_color=YELLOW,
            fill_opacity=1,
            stroke_width=3,
        ).set_z_index(10)

        self.bus_window = RoundedRectangle(
            width=2.16,
            height=0.62,
            corner_radius=0.08,
            color=GRAY_B,
            fill_color=BLUE_E,
            fill_opacity=1,
            stroke_width=3,
        ).shift(UP * 0.22 + LEFT * 0.14).set_z_index(11)

        driver_window = RoundedRectangle(
            width=0.34,
            height=0.55,
            corner_radius=0.07,
            color=GRAY_B,
            fill_color=BLUE_E,
            fill_opacity=1,
            stroke_width=3,
        ).shift(RIGHT * 1.13 + UP * 0.22).set_z_index(11)

        stripe = Rectangle(
            width=3.0, height=0.10, stroke_width=0,
            fill_color=BLACK, fill_opacity=1,
        ).shift(DOWN * 0.28).set_z_index(12)

        wheels = VGroup(*[
            Circle(radius=0.27, color=BLACK, fill_color=BLACK, fill_opacity=1)
            .move_to([x, -0.58, 0]).set_z_index(12)
            for x in (-0.95, 0.95)
        ])
        hubs = VGroup(*[
            Circle(radius=0.09, color=GRAY_B, fill_color=GRAY_B, fill_opacity=1)
            .move_to([x, -0.58, 0]).set_z_index(13)
            for x in (-0.95, 0.95)
        ])

        # These opaque frame bars sit above the LEDs.  Each crosses the lower
        # portion of one packed LED row, making every stored dot partly hidden.
        row_offsets = (LED_SPACING, 0.0, -LED_SPACING)
        self.window_occluders = VGroup(*[
            Rectangle(
                width=2.13,
                height=0.055,
                stroke_width=0,
                fill_color=YELLOW,
                fill_opacity=1,
            ).move_to(self.bus_window.get_center() + UP * (row_y - 0.045)).set_z_index(14)
            for row_y in row_offsets
        ])
        sill = Rectangle(
            width=2.18,
            height=0.10,
            stroke_width=0,
            fill_color=YELLOW,
            fill_opacity=1,
        ).move_to(self.bus_window.get_center() + DOWN * 0.275).set_z_index(14)
        self.window_occluders.add(sill)

        label = Text("Bus", font_size=22, color=BLACK).move_to(
            DOWN * 0.42
        ).set_z_index(13)

        return VGroup(
            body,
            self.bus_window,
            driver_window,
            stripe,
            wheels,
            hubs,
            self.window_occluders,
            label,
        )

    def _road_segment(self, start_alpha, end_alpha):
        """Approximate a portion of the smooth road for MoveAlongPath."""
        samples = np.linspace(start_alpha, end_alpha, 24)
        segment = VMobject()
        segment.set_points_as_corners([
            self.road.point_from_proportion(float(alpha)) for alpha in samples
        ])
        return segment

    def _drive_to_stop(self, start_alpha, end_alpha):
        segment = self._road_segment(start_alpha, end_alpha)
        self.play(MoveAlongPath(self.bus, segment, rate_func=smooth), run_time=0.48)

    def _exit_bus(self, start_alpha):
        """Drive the bus along the remaining road to its off-screen endpoint."""
        segment = self._road_segment(start_alpha, 1.0)
        self.play(MoveAlongPath(self.bus, segment, rate_func=smooth), run_time=0.65)

    def _offboard_retained_chunks(self):
        """Discard undelivered LEDs after the bus has left the visible frame."""
        for chunk in self.loaded_chunks:
            self.bus.remove(chunk)
            self.remove(chunk)
        self.loaded_chunks.clear()
        assert not self.loaded_chunks, "Retained LEDs must be removed before cycle B"

    # ------------------------------------------------------------------
    # Choreography

    def cycle_A(self):
        """Load ten RGB chunks, deliver one per stop, and leave the frame."""
        self._drive_to_stop(0.0, self.bus_home_alpha)
        self.wait(0.12)

        # Pack ten vertical RGB columns into the bus window.
        slot_xs = np.linspace(-0.86, 0.86, NUM_CHUNKS)
        slot_ys = (LED_SPACING, 0.0, -LED_SPACING)
        for chunk_index in range(NUM_CHUNKS):
            dots = VGroup(*[
                Dot(
                    self.house_load_point + LEFT * LED_SPACING * color_index,
                    radius=0.063,
                    color=color,
                ).set_z_index(13)
                for color_index, color in enumerate(CHUNK_COLORS)
            ])
            self.add(dots)

            targets = [
                self.bus_window.get_center()
                + RIGHT * slot_xs[chunk_index]
                + UP * slot_ys[color_index]
                for color_index in range(LEDS_PER_CHUNK)
            ]
            for dot, target in zip(dots, targets):
                self.play(dot.animate.move_to(target), run_time=0.24)
            self.wait(0.15)

            # Re-parenting the chunk makes it travel with the bus.  The frame
            # bars have a higher z-index and continue to occlude each dot.
            self.remove(dots)
            self.bus.add(dots)
            self.loaded_chunks.append(dots)

        previous_alpha = self.bus_home_alpha
        for stop, stop_alpha in zip(self.stops, self.stop_alphas):
            stop_alpha = float(stop_alpha)
            self._drive_to_stop(previous_alpha, stop_alpha)

            chunk = self.loaded_chunks.pop(0)
            self.bus.remove(chunk)
            self.add(chunk)
            landing_offsets = (LEFT * LED_SPACING, ORIGIN, RIGHT * LED_SPACING)
            for dot, offset in zip(chunk, landing_offsets):
                self.play(
                    dot.animate.move_to(stop.board.get_center() + offset),
                    run_time=0.24,
                )
            self.play(
                stop.light_animation(),
                FadeOut(chunk, scale=0.35),
                run_time=0.26,
            )
            previous_alpha = stop_alpha

        self._exit_bus(previous_alpha)
        self._offboard_retained_chunks()

    def cycle_B(self):
        """Return empty, switch every stop off, and reset the loop state."""
        assert not self.loaded_chunks, "Cycle B bus must be empty"
        # This reset is invisible because both positions are beyond the frame.
        self.bus.move_to(self.bus_entry)
        self._drive_to_stop(0.0, self.bus_home_alpha)
        self.wait(0.18)

        previous_alpha = self.bus_home_alpha
        for stop, stop_alpha in zip(self.stops, self.stop_alphas):
            stop_alpha = float(stop_alpha)
            self._drive_to_stop(previous_alpha, stop_alpha)
            self.play(stop.unlight_animation(), run_time=0.22)
            previous_alpha = stop_alpha

        self._exit_bus(previous_alpha)
        self.wait(0.2)
