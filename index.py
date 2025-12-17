import csv
import sys
import os
import argparse
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'libs'))
from tabulate import tabulate


# Создание файла
def createFileReport(rows):
    current_date = datetime.now().strftime('%Y-%m-%d')
    with open('report_' + current_date + '.txt', 'w') as f:
        for row in rows:
            f.write(' '.join(map(str, row)) + '\n')



def csvParser(csvLinks):
    """
    Формирует массив со словарями, где ключи словарей
    это имена сотрудников, а значения словарей другие словари с
    их свойствами
    
    :param csvLinks: лист ссылок на csv файлы
    """
    result = []  # список файлов

    for csvLink in csvLinks:
        file_dict = {}  # словарь для текущего файла
        with open(csvLink, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader)

            for row in reader:
                name = row[headers.index('name')]  # ключ словаря
                # словарь остальных колонок
                employee_data = {}

                for i in range(len(headers)):
                    header = headers[i]
                    if header != 'name':
                        employee_data[header] = row[i]

                file_dict[name] = employee_data

        result.append(file_dict)  # добавляем словарь текущего файла в массив

    return result


def sortByProperty(employees, property_name, reverse=False):
    """
    Сортирует словарь сотрудников по указанному свойству.

    :param employees: словарь сотрудников
    :param property_name: свойство для сортировки
    :param reverse: если True — сортировка по убыванию
    :return: новый отсортированный словарь
    """
    # Проверяем, что свойство существует хотя бы у одного сотрудника
    if not any(property_name in info for info in employees.values()):
        raise ValueError(f"Свойство '{property_name}' не найдено ни у одного сотрудника.")
    
    # Сортируем и создаём новый словарь
    sorted_employees = dict(
        sorted(employees.items(), key=lambda item: item[1][property_name], reverse=reverse)
    )
    return sorted_employees

        
def mergeDictionaries(arrDicts):
    """
    Формирует единый словарь сотрудников со свтойствами,
    где у свойств completed_tasks и performance
    нахдятся средние арифметические значения
    
    :param arrDicts: массив словарей
    """
    
    # Массив с ключами, где нужно находить среднее арифметическое число
    arithmeticMeanColumns = ['completed_tasks', 'performance']
    
    # Составляем массив ключей из свойств сотрудников
    first_employee = next(iter(arrDicts[0].values()))
    keys_list = list(first_employee.keys())
    result = {}
    
    # перебор словарей
    for dict in arrDicts:
        # перебор сотрудников key - сотрудник, value - его свойства
        for key, value in dict.items():
            # перебор свойств сотрудников
            meanColumnsValue = {
                'completed_tasks': [],
                'performance': []
            }
            
            valueNew = {}
            for keyPerson in keys_list:
                # Если не нужно находить среднее арифметическое, то просто заменяем
                if (keyPerson not in arithmeticMeanColumns):
                    valueNew[keyPerson] = value[keyPerson]
                # Если нужно находить среднее арифметическое добавляем в массив
                else:
                    meanColumnsValue[keyPerson].append(value[keyPerson])
            
            # Вычисляем среднее арифметическое
            tasks = [int(x) for x in meanColumnsValue['completed_tasks']]
            valueNew['completed_tasks'] = sum(tasks) / len(tasks) if tasks else 0

            performance = [float(x) for x in meanColumnsValue['performance']]
            valueNew['performance'] = sum(performance) / len(performance) if performance else 0

            
            result[key] = valueNew
    
    return result


def dictToTableRows(sorted_data, report_column, report_column_value=None):
    """
    Преобразует словарь сотрудников в строки для tabulate.
    
    :param sorted_data: словарь сотрудников
    :param report_column: имя свойства для вывода
    :param report_column_value: фильтр по значению свойства (если не arithmeticMeanColumns)
    :return: список строк для tabulate
    """
    arithmeticMeanColumns = ['completed_tasks', 'performance']
    
    if report_column_value is None and report_column not in arithmeticMeanColumns:
        raise ValueError(f"Для колонки '{report_column}' нужно передать --search")
    
    rows = []
    for name, info in sorted_data.items():
        # если колонка фильтруется по конкретному значению
        if report_column not in arithmeticMeanColumns:
            # проверка вхождения подстроки
            if report_column_value.lower() not in str(info[report_column]).lower():
                continue
        rows.append([name, info['position'], info[report_column]])
    
    return rows


def main():
    parser = argparse.ArgumentParser()

    # Аргументы скрипта
    parser.add_argument('--files', help='ссылка на файл/ы', nargs='+', required=False)
    parser.add_argument('--report', help='имя колонки для отчета', required=False)
    parser.add_argument('--sort', help='Имя колонки для сортировки и > или <', required=False)
    parser.add_argument('--search', help='Искомое свойство сотрудника', required=False)
    parser.add_argument('--save', help='Сохранить в txt файл', action='store_true')

    args = parser.parse_args()

    # Дефолтные значения
    csvLinks = './csvFiles/employees.csv'
    reportColumnName = 'performance'
    sortColumnName = 'performance<'

    if args.files:
        csvLinks = args.files
    if args.report:
        reportColumnName = args.report
    if args.sort:
        sortColumnName = args.sort

    sortOperator = sortColumnName[-1]
    sortColumn = sortColumnName[:-1]

    match sortOperator:
        case '>':
            reverseSort = True
        case '<':
            reverseSort = False
        case _:
            raise Exception('Ошибка: не верный оператор сортировки')

    # Парсинг csv
    resultParser = csvParser(csvLinks)
    
    # Формируем единый словарь
    mergedData = mergeDictionaries(resultParser)
            
    # сортируем
    sortedData = sortByProperty(mergedData, sortColumn, reverseSort)
    
    if args.search: 
        rows = dictToTableRows(sortedData, reportColumnName, args.search)
    else:
        # создаём строки для табличного вывода
        rows = dictToTableRows(sortedData, reportColumnName)
    
    # выводим в консоль
    print(tabulate(rows, headers=['name', 'position', reportColumnName], tablefmt='fancy_grid'))

    if args.save:
        createFileReport(rows)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(e)
        sys.exit(1)
