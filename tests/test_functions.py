import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from index import csvParser, sortByProperty, mergeDictionaries, dictToTableRows


# тест для csvParser
def test_csvParser_returns_list_of_dicts():
    data = csvParser(['./csvFiles/employees1.csv'])
    assert isinstance(data, list)
    assert all(isinstance(d, dict) for d in data)

# тест для sortByProperty
def test_sortByProperty_ascending():
    employees = {
        'Alice': {'performance': 2},
        'Bob': {'performance': 1}
    }
    sorted_employees = sortByProperty(employees, 'performance', reverse=False)
    assert list(sorted_employees.keys()) == ['Bob', 'Alice']

# тест для mergeDictionaries
def test_mergeDictionaries_calculates_average():
    input_dicts = [
        {'Alice': {'completed_tasks': '2', 'performance': '3.0'}},
        {'Alice': {'completed_tasks': '4', 'performance': '5.0'}}
    ]
    merged = mergeDictionaries(input_dicts)
    assert merged['Alice']['completed_tasks'] == 3  # (2+4)/2
    assert merged['Alice']['performance'] == 4.0    # (3.0+5.0)/2

# тест для dictToTableRows
def test_dictToTableRows_filters_by_value():
    data = {
        'Alice': {'position': 'Dev', 'skills': 'Python, C++', 'completed_tasks': 5, 'performance': 4.0}
    }
    rows = dictToTableRows(data, 'skills', 'Python')
    assert len(rows) == 1
    assert rows[0][0] == 'Alice'
