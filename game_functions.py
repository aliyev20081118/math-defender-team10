"""Event handling, collision detection, and screen rendering functions."""

import random
import sys
from time import sleep
import pygame
from chalk import Chalk
from settings import DIFFICULTY_PROFILES
from target import NumberTarget


def create_chalk_dust(ai_settings) -> list:
    """Create subtle floating chalk dust particles for fallback background."""
    nodes = []
    for _ in range(ai_settings.dust_count):
        x = random.randint(0, ai_settings.screen_width)
        y = random.randint(0, ai_settings.screen_height)
        radius = random.choice([1, 2])
        speed = 0.4 + (radius * 0.3)
        color = random.choice([(210, 225, 215), (180, 205, 190), (240, 245, 240)])
        nodes.append([x, float(y), radius, speed, color])
    return nodes


def draw_background(ai_settings, screen, chalk_dust: list) -> None:
    """Draw the chalkboard background image/video or fallback chalkboard surface."""
    bg_surface = ai_settings.get_background_frame()
    if bg_surface is not None:
        screen.blit(bg_surface, (0, 0))
        return

    screen.fill(ai_settings.bg_color)
    for x in range(0, ai_settings.screen_width, 60):
        pygame.draw.line(
            screen, ai_settings.grid_color, (x, 0), (x, ai_settings.screen_height)
        )
    for y in range(0, ai_settings.screen_height, 60):
        pygame.draw.line(
            screen, ai_settings.grid_color, (0, y), (ai_settings.screen_width, y)
        )

    for node in chalk_dust:
        node[1] += node[3]
        if node[1] > ai_settings.screen_height:
            node[1] = 0.0
            node[0] = random.randint(0, ai_settings.screen_width)
        pygame.draw.circle(screen, node[4], (node[0], int(node[1])), node[2])


def check_events(
    ai_settings,
    screen,
    stats,
    sb,
    menu,
    holder,
    targets,
    chalks,
    effects: list,
    sounds: dict,
) -> None:
    """Respond to keyboard and mouse events."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if ai_settings.video_cap is not None:
                ai_settings.video_cap.release()
            stats.save_progress()
            pygame.quit()
            sys.exit()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                if ai_settings.video_cap is not None:
                    ai_settings.video_cap.release()
                stats.save_progress()
                pygame.quit()
                sys.exit()

            if not stats.game_active:
                if event.key == pygame.K_TAB:
                    menu.toggle_mode()
                elif event.key == pygame.K_d:
                    menu.cycle_difficulty()
                elif event.key in (pygame.K_p, pygame.K_RETURN, pygame.K_SPACE):
                    start_game(
                        ai_settings,
                        screen,
                        stats,
                        sb,
                        menu,
                        holder,
                        targets,
                        chalks,
                        effects,
                    )
            else:
                if event.key == pygame.K_RIGHT:
                    holder.moving_right = True
                elif event.key == pygame.K_LEFT:
                    holder.moving_left = True
                elif event.key == pygame.K_UP:
                    holder.moving_up = True
                elif event.key == pygame.K_DOWN:
                    holder.moving_down = True
                elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    holder.turbo = True
                elif event.key == pygame.K_SPACE:
                    fire_chalk(ai_settings, screen, holder, chalks, sounds)
                elif event.key == pygame.K_e:
                    activate_protect(ai_settings, stats, holder, effects)
                elif event.key == pygame.K_f:
                    activate_eraser_bomb(
                        ai_settings, stats, holder, targets, effects, sounds
                    )
                elif event.key == pygame.K_ESCAPE:
                    stats.game_active = False
                    stats.save_progress()
                    pygame.mouse.set_visible(True)

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_RIGHT:
                holder.moving_right = False
            elif event.key == pygame.K_LEFT:
                holder.moving_left = False
            elif event.key == pygame.K_UP:
                holder.moving_up = False
            elif event.key == pygame.K_DOWN:
                holder.moving_down = False
            elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                holder.turbo = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not stats.game_active:
                if menu.handle_click(event.pos):
                    start_game(
                        ai_settings,
                        screen,
                        stats,
                        sb,
                        menu,
                        holder,
                        targets,
                        chalks,
                        effects,
                    )


def start_game(
    ai_settings, screen, stats, sb, menu, holder, targets, chalks, effects: list
) -> None:
    """Start a new game session with the selected difficulty profile."""
    ai_settings.initialize_dynamic_settings(stats.difficulty)
    pygame.mouse.set_visible(False)

    holder.set_holder_index(stats.selected_holder)
    holder.reset_position(sideways=menu.sideways_mode)

    stats.start_new_round(bonus_lives=holder.specs["bonus_lives"])
    stats.game_active = True

    targets.empty()
    chalks.empty()
    effects.clear()
    sb.prep_all()


def next_math_wave(
    ai_settings, stats, sb, targets, sounds: dict
) -> None:
    """Generate the next question without erasing remaining numbers on screen."""
    for old_target in targets.sprites():
        old_target.is_correct = False

    stats.solved_in_level += 1
    if stats.solved_in_level >= 3:
        stats.solved_in_level = 0
        stats.level += 1
        ai_settings.increase_speed()
        sb.prep_level()
        if "level_up" in sounds:
            sounds["level_up"].play()

    stats.generate_math_problem(append=True)
    sb.prep_math_question()


def fire_chalk(
    ai_settings, screen, holder, chalks, sounds: dict
) -> None:
    """Check projectile limit and fire a single precise chalk stick."""
    if len(chalks) >= ai_settings.chalks_allowed:
        return

    chalks.add(Chalk(ai_settings, screen, holder, offset=0))

    if "throw" in sounds:
        sounds["throw"].play()


def activate_protect(ai_settings, stats, holder, effects: list) -> None:
    """Activate the 20-second shield using the [E] key."""
    now = pygame.time.get_ticks()
    if now < stats.protect_end_ms:
        return
    if stats.protect_count <= 0:
        add_floating_text(
            effects,
            holder.rect.centerx,
            holder.rect.top - 20,
            "No Shield Left!",
            (255, 100, 110),
        )
        return

    stats.protect_count -= 1
    stats.protect_end_ms = now + ai_settings.protect_duration_ms
    stats.save_progress()
    add_floating_text(
        effects,
        holder.rect.centerx,
        holder.rect.top - 24,
        "20s SHIELD ACTIVE!",
        (0, 255, 195),
    )


def activate_eraser_bomb(
    ai_settings, stats, holder, targets, effects: list, sounds: dict
) -> None:
    """Erase up to 3 wrong number targets using the [F] key."""
    if not stats.has_bomb or len(targets) == 0:
        return

    now = pygame.time.get_ticks()
    if now - stats.last_bomb_ms < ai_settings.bomb_cooldown_ms:
        return

    stats.last_bomb_ms = now
    wrong_targets = [
        t for t in targets.sprites() if t.number != stats.math_answer
    ][: ai_settings.bomb_max_targets]

    effects.append(
        {
            "type": "ring",
            "x": holder.rect.centerx,
            "y": holder.rect.centery,
            "radius": 20,
            "max_radius": 520,
            "color": (80, 180, 255),
        }
    )

    for target in wrong_targets:
        targets.remove(target)
        add_floating_text(
            effects,
            target.rect.centerx,
            target.rect.centery,
            "ERASED",
            (120, 200, 255),
        )

    if "hit" in sounds:
        sounds["hit"].play()
    stats.save_progress()


def add_floating_text(
    effects: list, x: int, y: int, text: str, color: tuple[int, int, int]
) -> None:
    """Spawn rising floating feedback text on the screen."""
    effects.append(
        {
            "type": "text",
            "x": float(x),
            "y": float(y),
            "text": text,
            "color": color,
            "life": 45,
        }
    )


def update_chalks(
    ai_settings, screen, stats, sb, holder, targets, chalks, effects: list, sounds: dict
) -> None:
    """Update chalk projectiles and check whether the hit target matches the active answer."""
    chalks.update()

    screen_rect = screen.get_rect()
    for chalk in chalks.copy():
        if chalk.rect.bottom <= 0 or chalk.rect.left >= screen_rect.right:
            chalks.remove(chalk)

    collisions = pygame.sprite.groupcollide(chalks, targets, True, False)
    if not collisions:
        return

    profile = DIFFICULTY_PROFILES.get(stats.difficulty, DIFFICULTY_PROFILES["medium"])

    for chalk, hit_targets in collisions.items():
        for target in hit_targets:
            if target not in targets:
                continue

            targets.remove(target)

            if target.number == stats.math_answer:
                pts = profile["points"] + (5 if target.is_coin_target else 0)
                c_rew = profile["coins"] + (8 if target.is_coin_target else 0)
                stats.score += pts
                stats.coins += c_rew
                stats.max_score = max(stats.max_score, stats.score)
                sb.prep_score()
                sb.prep_high_score()

                add_floating_text(
                    effects,
                    target.rect.centerx,
                    target.rect.centery,
                    f"CORRECT! +{pts}",
                    (0, 255, 195),
                )
                if "hit" in sounds:
                    sounds["hit"].play()

                next_math_wave(ai_settings, stats, sb, targets, sounds)
                stats.save_progress()
                return
            else:
                shield_active = pygame.time.get_ticks() < stats.protect_end_ms
                if shield_active:
                    add_floating_text(
                        effects,
                        target.rect.centerx,
                        target.rect.centery,
                        "SHIELD BLOCKED!",
                        (0, 255, 195),
                    )
                else:
                    add_floating_text(
                        effects,
                        target.rect.centerx,
                        target.rect.centery,
                        f"WRONG! ({target.number})",
                        (255, 95, 110),
                    )
                    holder_hit(
                        ai_settings,
                        screen,
                        stats,
                        sb,
                        holder,
                        targets,
                        chalks,
                        effects,
                        sounds,
                    )
                    return


def update_wave_spawner(ai_settings, screen, stats, holder, targets) -> None:
    """Spawn queued answer candidates one by one continuously."""
    if not stats.candidate_queue:
        return

    stats.spawn_timer -= 1
    if stats.spawn_timer <= 0:
        num, is_corr = stats.candidate_queue.pop(0)
        stats.targets_to_spawn = len(stats.candidate_queue)
        targets.add(
            NumberTarget(
                ai_settings,
                screen,
                number=num,
                is_correct=is_corr,
                is_coin_target=(is_corr and random.random() < 0.35),
                sideways=holder.sideways_mode,
                level=stats.level,
            )
        )
        stats.spawn_timer = random.randint(45, 85)


def holder_hit(
    ai_settings, screen, stats, sb, holder, targets, chalks, effects: list, sounds: dict
) -> None:
    """Deduct a life on wrong hit, collision, or missed correct answer."""
    if "hit" in sounds:
        sounds["hit"].play()

    if stats.holders_left > 1:
        stats.holders_left -= 1
        sb.prep_holders()
        targets.empty()
        chalks.empty()
        effects.clear()
        stats.generate_math_problem(append=False)
        sb.prep_math_question()
        holder.reset_position(sideways=holder.sideways_mode)
        sleep(0.45)
    else:
        stats.holders_left = 0
        sb.prep_holders()
        stats.game_active = False
        stats.save_progress()
        pygame.mouse.set_visible(True)
        if "game_over" in sounds:
            sounds["game_over"].play()


def update_targets(
    ai_settings, screen, stats, sb, holder, targets, chalks, effects: list, sounds: dict
) -> None:
    """Update circular targets, check player collisions, and handle escaped targets."""
    update_wave_spawner(ai_settings, screen, stats, holder, targets)
    targets.update()

    shield_active = pygame.time.get_ticks() < stats.protect_end_ms
    profile = DIFFICULTY_PROFILES.get(stats.difficulty, DIFFICULTY_PROFILES["medium"])

    collided = pygame.sprite.spritecollideany(holder, targets)
    if collided is not None:
        targets.remove(collided)
        if shield_active:
            if collided.number == stats.math_answer:
                stats.score += profile["points"]
                sb.prep_score()
                next_math_wave(ai_settings, stats, sb, targets, sounds)
            stats.save_progress()
        else:
            holder_hit(
                ai_settings, screen, stats, sb, holder, targets, chalks, effects, sounds
            )
            return

    screen_rect = screen.get_rect()
    for target in list(targets.sprites()):
        escaped = (
            target.rect.right <= 0
            if holder.sideways_mode
            else target.rect.top >= screen_rect.bottom
        )
        if escaped:
            targets.remove(target)
            if target.is_correct and target.number == stats.math_answer:
                if shield_active:
                    next_math_wave(ai_settings, stats, sb, targets, sounds)
                else:
                    holder_hit(
                        ai_settings,
                        screen,
                        stats,
                        sb,
                        holder,
                        targets,
                        chalks,
                        effects,
                        sounds,
                    )
                    return

    if len(targets) == 0 and not stats.candidate_queue:
        next_math_wave(ai_settings, stats, sb, targets, sounds)


def update_and_draw_effects(screen, effects: list) -> None:
    """Render shockwave rings and rising score feedback texts."""
    font = pygame.font.SysFont(None, 24, bold=True)
    for eff in list(effects):
        if eff["type"] == "ring":
            eff["radius"] += 16
            if eff["radius"] >= eff["max_radius"]:
                effects.remove(eff)
                continue
            pygame.draw.circle(
                screen,
                eff["color"],
                (int(eff["x"]), int(eff["y"])),
                int(eff["radius"]),
                width=3,
            )
        elif eff["type"] == "text":
            eff["y"] -= 1.1
            eff["life"] -= 1
            if eff["life"] <= 0:
                effects.remove(eff)
                continue
            surf = font.render(eff["text"], True, eff["color"])
            screen.blit(surf, surf.get_rect(center=(int(eff["x"]), int(eff["y"]))))


def update_screen(
    ai_settings,
    screen,
    stats,
    sb,
    menu,
    holder,
    targets,
    chalks,
    effects: list,
    chalk_dust: list,
) -> None:
    """Render all game entities or the main menu."""
    draw_background(ai_settings, screen, chalk_dust)

    if not stats.game_active:
        menu.draw()
        pygame.display.flip()
        return

    for chalk in chalks.sprites():
        chalk.draw_chalk()

    holder.blitme()

    if pygame.time.get_ticks() < stats.protect_end_ms:
        pygame.draw.circle(
            screen,
            (0, 255, 195),
            holder.rect.center,
            max(holder.rect.width, holder.rect.height) // 2 + 14,
            width=3,
        )

    targets.draw(screen)
    for target in targets.sprites():
        target.draw_extras()

    update_and_draw_effects(screen, effects)
    sb.show_score()

    pygame.display.flip()
