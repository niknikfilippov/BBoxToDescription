import adsk.core, adsk.fusion, traceback, os

app = None
ui = None
handlers = []
CMD_ID = 'BBoxToDescriptionCmd'
PANEL_ID = 'SolidModifyPanel'


def update_descriptions(design):
    components = {
        component.id: component
        for component in design.allComponents
        if component.parentDesign == design
    }
    planned = {}
    skipped = {}
    for occurrence in design.rootComponent.allOccurrences:
        path = occurrence.fullPathName
        try:
            component = occurrence.component
            if component is None:
                skipped[path] = 'компонент недоступен'
                continue
            if occurrence.isReferencedComponent or component.parentDesign != design:
                skipped[path] = 'внешняя ссылка'
                continue

            # Keep the original assembly axes and last-occurrence rule.
            bounds = occurrence.boundingBox
            if bounds is None:
                skipped[path] = 'габариты недоступны'
                continue

            low, high = bounds.minPoint, bounds.maxPoint
            dimensions = (
                abs(high.x - low.x) * 10,
                abs(high.y - low.y) * 10,
                abs(high.z - low.z) * 10,
            )
            size_text = ' x '.join(f'{size:.1f}' for size in dimensions)
            planned[component.id] = (path, size_text + ' mm')
        except RuntimeError as error:
            skipped[path] = str(error)

    attempted = set()
    failures = {}
    for component_id, (_path, description) in planned.items():
        component = components.get(component_id)
        if component is None:
            failures[component_id] = 'компонент недоступен в текущей модели'
            continue
        try:
            if component.description != description:
                attempted.add(component_id)
                component.description = description
        except RuntimeError as error:
            failures[component_id] = str(error)

    updated = 0
    current = 0
    for component_id, (_path, description) in planned.items():
        if component_id in failures:
            continue
        component = components[component_id]
        try:
            if component.description != description:
                failures[component_id] = 'Fusion не подтвердил запись'
            elif component_id in attempted:
                updated += 1
            else:
                current += 1
        except RuntimeError as error:
            failures[component_id] = str(error)

    problems = [f'{planned[component_id][0]} — {reason}' for component_id, reason in failures.items()]
    problems.extend(f'{path} — {reason}' for path, reason in skipped.items())
    return updated, current, problems


class CommandExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        try:
            design = adsk.fusion.Design.cast(app.activeProduct)
            if not design:
                ui.messageBox('Откройте документ Fusion 360.')
                return

            updated, current, problems = update_descriptions(design)
            message = f'Обновлено компонентов: {updated}\nУже актуально: {current}'
            if problems:
                message += '\n\nБез обновления:\n' + '\n'.join(problems)
            ui.messageBox(message)
        except:
            ui.messageBox('Ошибка:\n' + traceback.format_exc())


class CommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        try:
            cmd = args.command
            on_execute = CommandExecuteHandler()
            cmd.execute.add(on_execute)
            handlers.append(on_execute)
        except:
            ui.messageBox('Ошибка при создании команды:\n' + traceback.format_exc())


def run(context):
    global app, ui
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        cmd_defs = ui.commandDefinitions
        if cmd_defs.itemById(CMD_ID):
            cmd_defs.itemById(CMD_ID).deleteMe()

        icon_dir = os.path.join(os.path.dirname(__file__), 'resources')
        cmd_def = cmd_defs.addButtonDefinition(
            CMD_ID,
            'BBox → Description',
            'Записать габаритные размеры компонентов в их описание',
            icon_dir
        )

        on_created = CommandCreatedHandler()
        cmd_def.commandCreated.add(on_created)
        handlers.append(on_created)

        toolbar_panel = ui.allToolbarPanels.itemById(PANEL_ID)
        if toolbar_panel:
            toolbar_panel.controls.addCommand(cmd_def)

    except:
        if ui:
            ui.messageBox('Ошибка запуска add-in:\n' + traceback.format_exc())


def stop(context):
    try:
        toolbar_panel = ui.allToolbarPanels.itemById(PANEL_ID)
        if toolbar_panel:
            ctrl = toolbar_panel.controls.itemById(CMD_ID)
            if ctrl:
                ctrl.deleteMe()

        cmd_def = ui.commandDefinitions.itemById(CMD_ID)
        if cmd_def:
            cmd_def.deleteMe()
    except:
        if ui:
            ui.messageBox('Ошибка остановки add-in:\n' + traceback.format_exc())
